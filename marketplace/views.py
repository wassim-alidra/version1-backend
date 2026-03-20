import json
from functools import wraps
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from .models import (
    Product, FarmerProduct, Order, OrderItem, Delivery, 
    Cart, CartItem, Buyer, Farmer, Transporter
)

def role_required(allowed_roles):
    """
    Simple beginner-friendly decorator for Role-Based Access Control (RBAC).
    Usage example:
    @role_required(['farmer'])
    def my_farmer_view(request): ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse({"error": "Authentication required"}, status=401)
            if request.user.role not in allowed_roles and request.user.role != 'admin':
                return HttpResponseForbidden("Permission denied. Invalid role.")
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

def health_check(request):
    """Simple health check endpoint."""
    return JsonResponse({"status": "ok", "message": "AgriGov Marketplace Backend is running."})

def product_list(request):
    """List of official products created by Ministry."""
    products = Product.objects.all().values('id', 'name', 'category__name', 'description')
    return JsonResponse({"products": list(products)})

def farmer_product_list(request):
    """List of products offered by farmers."""
    offers = FarmerProduct.objects.filter(status='available').values(
        'id', 
        'farmer__user__username',
        'product__name',
        'quantity',
        'price_per_kg'
    )
    return JsonResponse({"farmer_offers": list(offers)})

# --- ORDER LOGIC ---

@csrf_exempt
def create_order(request):
    """Creates orders from the buyer's active cart. Groups by farmer."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            buyer_id = data.get('buyer_id')
            cart = Cart.objects.filter(buyer_id=buyer_id, status='active').first()
            
            if not cart or not cart.items.exists():
                return JsonResponse({"error": "No active cart or cart is empty."}, status=400)

            # Group cart items by farmer so one order goes to one farmer
            # This respects the business logic of farmer accepting/rejecting their specific order
            items_by_farmer = {}
            for item in cart.items.select_related('farmer_product__farmer'):
                f_id = item.farmer_product.farmer.id
                if f_id not in items_by_farmer:
                    items_by_farmer[f_id] = []
                items_by_farmer[f_id].append(item)

            created_orders = []
            for farmer_id, items in items_by_farmer.items():
                total = sum(item.quantity * item.unit_price for item in items)
                order = Order.objects.create(buyer_id=buyer_id, total_amount=total, status='pending')
                
                for item in items:
                    subtotal = item.quantity * item.unit_price
                    OrderItem.objects.create(
                        order=order,
                        farmer_product=item.farmer_product,
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                        subtotal=subtotal
                    )
                created_orders.append(order.id)

            # Mark cart as checked out
            cart.status = 'checked_out'
            cart.save()

            return JsonResponse({"message": "Orders created successfully", "order_ids": created_orders})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

def buyer_orders(request):
    buyer_id = request.GET.get('buyer_id')
    orders = Order.objects.filter(buyer_id=buyer_id).values(
        'id', 'total_amount', 'status', 'order_date'
    )
    return JsonResponse({"orders": list(orders)})

def farmer_incoming_orders(request):
    farmer_id = request.GET.get('farmer_id')
    # Find all orders that have items belonging to this farmer
    orders = Order.objects.filter(items__farmer_product__farmer_id=farmer_id).distinct().values(
        'id', 'buyer__user__username', 'total_amount', 'status', 'order_date'
    )
    return JsonResponse({"incoming_orders": list(orders)})

@csrf_exempt
def accept_order(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            order_id = data.get('order_id')
            farmer_id = data.get('farmer_id') # Useful for validation later if Auth is added
            
            order = Order.objects.get(id=order_id, status='pending')
            order.status = 'accepted'
            order.save()

            # Create Delivery record immediately when accepted
            Delivery.objects.create(order=order, delivery_status='waiting')

            return JsonResponse({"message": f"Order {order_id} accepted and Delivery record created."})
        except Order.DoesNotExist:
            return JsonResponse({"error": "Order not found or not pending."}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

@csrf_exempt
def reject_order(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            order_id = data.get('order_id')
            
            order = Order.objects.get(id=order_id, status='pending')
            order.status = 'rejected'
            order.save()
            return JsonResponse({"message": f"Order {order_id} rejected."})
        except Order.DoesNotExist:
            return JsonResponse({"error": "Order not found or not pending."}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

# --- DELIVERY LOGIC ---

def available_deliveries(request):
    """Transporters can view all deliveries waiting to be assigned."""
    deliveries = Delivery.objects.filter(delivery_status='waiting').values(
        'id', 'order__id', 'order__buyer__user__username', 'order__order_date'
    )
    return JsonResponse({"available_deliveries": list(deliveries)})

@csrf_exempt
def accept_delivery(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            delivery_id = data.get('delivery_id')
            transporter_id = data.get('transporter_id')

            delivery = Delivery.objects.get(id=delivery_id, delivery_status='waiting')
            transporter = Transporter.objects.get(id=transporter_id)

            delivery.transporter = transporter
            delivery.delivery_status = 'assigned'
            delivery.save()

            return JsonResponse({"message": f"Delivery {delivery_id} accepted by transporter {transporter_id}."})
        except (Delivery.DoesNotExist, Transporter.DoesNotExist):
            return JsonResponse({"error": "Delivery or Transporter not found, or Delivery not waiting."}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

@csrf_exempt
def update_delivery_status(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            delivery_id = data.get('delivery_id')
            new_status = data.get('new_status')

            delivery = Delivery.objects.get(id=delivery_id)
            delivery.delivery_status = new_status
            delivery.save()

            # Sync order status to delivered if delivery is finished
            if new_status == 'delivered':
                order = delivery.order
                order.status = 'delivered'
                order.save()

            return JsonResponse({"message": f"Delivery status updated to {new_status}."})
        except Delivery.DoesNotExist:
            return JsonResponse({"error": "Delivery not found."}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

def track_delivery(request):
    order_id = request.GET.get('order_id')
    try:
        delivery = Delivery.objects.get(order_id=order_id)
        return JsonResponse({
            "delivery_id": delivery.id,
            "status": delivery.delivery_status,
            "transporter": delivery.transporter.user.username if delivery.transporter else None,
            "current_location": delivery.current_location,
            "tracking_notes": delivery.tracking_notes
        })
    except Delivery.DoesNotExist:
        return JsonResponse({"error": "No delivery found for this order."}, status=404)
