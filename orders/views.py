from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Cart, CartItem, Order, OrderItem
from .serializers import CartSerializer, CartItemSerializer, OrderSerializer, OrderItemSerializer
from users.permissions import IsBuyer, IsOwnerOrAdmin, IsFarmer

def buyer_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'buyer':
            messages.error(request, "Access denied. Buyer privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def farmer_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'farmer':
            messages.error(request, "Access denied. Farmer privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@farmer_required
def farmer_order_list(request):
    # Get orders that contain items from this farmer
    farmer = request.user.farmer_profile
    order_items = OrderItem.objects.filter(farmer_product__farmer=farmer).select_related('order', 'order__buyer__user', 'farmer_product__product')
    
    # Grouping by order
    orders_dict = {}
    for item in order_items:
        if item.order.id not in orders_dict:
            orders_dict[item.order.id] = {
                'order': item.order,
                'items': []
            }
        orders_dict[item.order.id]['items'].append(item)
    
    return render(request, 'orders/farmer/order_list.html', {'orders': orders_dict.values()})

@farmer_required
def farmer_order_update(request, order_id, action_val):
    order = get_object_or_404(Order, id=order_id)
    # Verify this order belongs to the farmer
    if not OrderItem.objects.filter(order=order, farmer_product__farmer=request.user.farmer_profile).exists():
        messages.error(request, "This order does not contain your products.")
        return redirect('farmer_order_list')
    
    if action_val == 'accept':
        order.status = 'accepted'
        order.save()
        # Create delivery on acceptance
        from deliveries.models import Delivery
        Delivery.objects.get_or_create(order=order)
        messages.success(request, f"Order #{order.id} accepted. Delivery mission created.")
    elif action_val == 'reject':
        order.status = 'rejected'
        order.save()
        messages.error(request, f"Order #{order.id} rejected.")
    
    return redirect('farmer_order_list')

# Web-based Buyer Views
@buyer_required
def cart_view(request):
    buyer = request.user.buyer_profile
    cart, created = Cart.objects.get_or_create(buyer=buyer, status='active')
    return render(request, 'orders/buyer/cart.html', {'cart': cart})

@buyer_required
def add_to_cart(request, product_id):
    from catalog.models import FarmerProduct
    buyer = request.user.buyer_profile
    farmer_product = get_object_or_404(FarmerProduct, id=product_id)
    cart, created = Cart.objects.get_or_create(buyer=buyer, status='active')
    
    # Check if item already in cart
    item, item_created = CartItem.objects.get_or_create(
        cart=cart, 
        farmer_product=farmer_product,
        defaults={'quantity': 1, 'unit_price': farmer_product.price_per_kg}
    )
    if not item_created:
        item.quantity += 1
        item.save()
    
    messages.success(request, f"{farmer_product.product.name} added to cart.")
    return redirect('marketplace')

@buyer_required
def place_order(request):
    buyer = request.user.buyer_profile
    cart = get_object_or_404(Cart, buyer=buyer, status='active')
    
    if not cart.items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('marketplace')
    
    # Create Order
    total = sum(item.quantity * item.unit_price for item in cart.items.all())
    order = Order.objects.create(buyer=buyer, total_amount=total)
    
    # Create OrderItems
    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            farmer_product=item.farmer_product,
            quantity=item.quantity,
            unit_price=item.unit_price,
            subtotal=item.quantity * item.unit_price
        )
    
    # Clear Cart
    cart.status = 'checked_out'
    cart.save()
    
    messages.success(request, "Order placed successfully!")
    return redirect('buyer_order_list')

@buyer_required
def buyer_order_list(request):
    orders = Order.objects.filter(buyer=request.user.buyer_profile).order_by('-order_date')
    return render(request, 'orders/buyer/order_list.html', {'orders': orders})

class CartViewSet(viewsets.ModelViewSet):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated, IsBuyer, IsOwnerOrAdmin]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return self.queryset
        return self.queryset.filter(buyer__user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(buyer=self.request.user.buyer_profile)

class CartItemViewSet(viewsets.ModelViewSet):
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated, IsBuyer]

    def perform_create(self, serializer):
        cart = serializer.validated_data['cart']
        # Enforce 1 item per cart logic
        if cart.items.exists():
            from rest_framework.exceptions import ValidationError
            raise ValidationError("Your cart already contains an item! Please checkout before adding a new product.")
        
        # Auto-calculate unit price
        farmer_product = serializer.validated_data['farmer_product']
        serializer.save(unit_price=farmer_product.price_per_kg)

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return self.queryset
        elif user.role == 'buyer':
            return self.queryset.filter(buyer__user=user)
        elif user.role == 'farmer':
            return self.queryset.filter(items__farmer_product__farmer__user=user).distinct()
        elif user.role == 'transporter':
            return self.queryset.filter(delivery__transporter__user=user)
        return self.queryset.none()
        
    @action(detail=True, methods=['post'], permission_classes=[IsFarmer])
    def accept_order(self, request, pk=None):
        order = self.get_object()
        # Ensure farmer owns products in this order
        has_product = order.items.filter(farmer_product__farmer__user=request.user).exists()
        if not has_product:
            return Response({'detail': 'Not your order'}, status=status.HTTP_403_FORBIDDEN)
            
        order.status = 'accepted'
        order.save()
        # Create delivery on acceptance
        from deliveries.models import Delivery
        Delivery.objects.get_or_create(order=order)
        return Response({'status': 'order accepted and delivery created'})

    @action(detail=True, methods=['post'], permission_classes=[IsFarmer])
    def reject_order(self, request, pk=None):
        order = self.get_object()
        # Authorization check
        has_product = order.items.filter(farmer_product__farmer__user=request.user).exists()
        if not has_product:
            return Response({'detail': 'Not your order'}, status=status.HTTP_403_FORBIDDEN)
            
        order.status = 'rejected'
        order.save()
        return Response({'status': 'order rejected'})
