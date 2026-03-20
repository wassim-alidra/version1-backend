from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import (
    Category, Product, Farmer, FarmerProduct, Buyer, Cart, CartItem, Transporter, Order, OrderItem, Delivery
)
from .forms import (
    CategoryForm, ProductForm, FarmerProfileForm, FarmerProductForm, 
    BuyerProfileForm, AddToCartForm, TransporterProfileForm, TestUserCreationForm,
    NotificationForm, ComplaintForm
)
from .models import User, Complaint, Notification

def home(request):
    return render(request, 'marketplace/home.html')

def test_create_user(request):
    if request.method == 'POST':
        form = TestUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Test User created successfully.")
            return redirect('test_create_user')
    else:
        form = TestUserCreationForm()
    
    users = User.objects.all().order_by('-id')
    return render(request, 'marketplace/test_create_user.html', {
        'form': form, 'users': users
    })

def ministry_dashboard(request):
    if request.method == 'POST':
        cat_form = CategoryForm(request.POST)
        prod_form = ProductForm(request.POST, request.FILES)
        notif_form = NotificationForm(request.POST)
        if 'add_category' in request.POST and cat_form.is_valid():
            cat_form.save()
            messages.success(request, "Category added successfully.")
            return redirect('ministry_dashboard')
        elif 'add_product' in request.POST and prod_form.is_valid():
            prod_form.save()
            messages.success(request, "Product added successfully.")
            return redirect('ministry_dashboard')
        elif 'send_notification' in request.POST and notif_form.is_valid():
            target_type = notif_form.cleaned_data['target_type']
            title = notif_form.cleaned_data['title']
            message = notif_form.cleaned_data['message']
            
            users_to_notify = []
            if target_type == 'all_users':
                users_to_notify = list(User.objects.all())
            elif target_type == 'all_farmers':
                users_to_notify = list(User.objects.filter(role='farmer'))
            elif target_type == 'specific_user':
                specific_user = notif_form.cleaned_data['user']
                if specific_user:
                    users_to_notify = [specific_user]
            
            for u in users_to_notify:
                Notification.objects.create(user=u, title=title, message=message)
            
            messages.success(request, f"Notification sent to {len(users_to_notify)} users.")
            return redirect('ministry_dashboard')
        elif 'mark_read_id' in request.POST:
            notif = get_object_or_404(Notification, id=request.POST.get('mark_read_id'))
            notif.is_read = True
            notif.save()
            messages.success(request, "Notification marked as read.")
            return redirect('ministry_dashboard')
    else:
        cat_form = CategoryForm()
        prod_form = ProductForm()
        notif_form = NotificationForm()

    categories = Category.objects.all()
    products = Product.objects.all()
    complaints = Complaint.objects.all().order_by('-complaint_date')
    notifications = Notification.objects.filter(user__role='admin').order_by('-created_at')
    return render(request, 'marketplace/ministry_dashboard.html', {
        'cat_form': cat_form, 'prod_form': prod_form, 'notif_form': notif_form,
        'categories': categories, 'products': products, 'complaints': complaints,
        'notifications': notifications
    })

def farmer_dashboard(request):
    if request.method == 'POST':
        profile_form = FarmerProfileForm(request.POST)
        offer_form = FarmerProductForm(request.POST)
        if 'add_profile' in request.POST and profile_form.is_valid():
            profile_form.save()
            messages.success(request, "Farmer Profile created.")
            return redirect('farmer_dashboard')
        elif 'add_offer' in request.POST and offer_form.is_valid():
            offer_form.save()
            messages.success(request, "Farmer Product Offer created.")
            return redirect('farmer_dashboard')
        elif 'accept_order' in request.POST:
            order = get_object_or_404(Order, id=request.POST.get('order_id'))
            order.status = 'accepted'
            order.save()
            Delivery.objects.create(order=order, delivery_status='waiting')
            messages.success(request, f"Order {order.id} accepted. Delivery created.")
            return redirect('farmer_dashboard')
        elif 'reject_order' in request.POST:
            order = get_object_or_404(Order, id=request.POST.get('order_id'))
            order.status = 'rejected'
            order.save()
            messages.success(request, f"Order {order.id} rejected.")
            return redirect('farmer_dashboard')
        elif 'mark_read_id' in request.POST:
            notif = get_object_or_404(Notification, id=request.POST.get('mark_read_id'))
            notif.is_read = True
            notif.save()
            messages.success(request, "Notification marked as read.")
            return redirect('farmer_dashboard')
    else:
        profile_form = FarmerProfileForm()
        offer_form = FarmerProductForm()

    farmers = Farmer.objects.all()
    offers = FarmerProduct.objects.all()
    orders = Order.objects.filter(items__farmer_product__farmer__isnull=False).distinct()
    notifications = Notification.objects.filter(user__role='farmer').order_by('-created_at')

    return render(request, 'marketplace/farmer_dashboard.html', {
        'profile_form': profile_form, 'offer_form': offer_form,
        'farmers': farmers, 'offers': offers, 'orders': orders,
        'notifications': notifications
    })

def buyer_dashboard(request):
    if request.method == 'POST':
        profile_form = BuyerProfileForm(request.POST)
        cart_form = AddToCartForm(request.POST)
        if 'add_profile' in request.POST and profile_form.is_valid():
            profile_form.save()
            messages.success(request, "Buyer Profile created.")
            return redirect('buyer_dashboard')
        elif 'add_to_cart' in request.POST and cart_form.is_valid():
            buyer = cart_form.cleaned_data['buyer_id']
            cart, created = Cart.objects.get_or_create(buyer=buyer, status='active')
            if not created and cart.items.exists():
                messages.error(request, "Your cart already contains an item! Please checkout before adding a new product.")
            else:
                f_prod = cart_form.cleaned_data['farmer_product']
                qty = cart_form.cleaned_data['quantity']
                CartItem.objects.create(
                    cart=cart, farmer_product=f_prod, quantity=qty, unit_price=f_prod.price_per_kg
                )
                messages.success(request, "Item added to cart.")
            return redirect('buyer_dashboard')
        elif 'checkout_cart' in request.POST:
            buyer = get_object_or_404(Buyer, id=request.POST.get('buyer_id'))
            cart = Cart.objects.filter(buyer=buyer, status='active').first()
            if cart and cart.items.exists():
                items_by_farmer = {}
                for item in cart.items.select_related('farmer_product__farmer'):
                    f_id = item.farmer_product.farmer.id
                    if f_id not in items_by_farmer:
                        items_by_farmer[f_id] = []
                    items_by_farmer[f_id].append(item)
                
                for f_id, items in items_by_farmer.items():
                    total = sum(i.quantity * i.unit_price for i in items)
                    order = Order.objects.create(buyer=buyer, total_amount=total, status='pending')
                    for i in items:
                        OrderItem.objects.create(
                            order=order, farmer_product=i.farmer_product,
                            quantity=i.quantity, unit_price=i.unit_price, subtotal=i.quantity*i.unit_price
                        )
                cart.status = 'checked_out'
                cart.save()
                messages.success(request, "Checkout successful (orders created).")
            else:
                messages.error(request, "No active cart or cart is empty.")
            return redirect('buyer_dashboard')
        elif 'mark_read_id' in request.POST:
            notif = get_object_or_404(Notification, id=request.POST.get('mark_read_id'))
            notif.is_read = True
            notif.save()
            messages.success(request, "Notification marked as read.")
            return redirect('buyer_dashboard')
    else:
        profile_form = BuyerProfileForm()
        cart_form = AddToCartForm()

    buyers = Buyer.objects.all()
    offers = FarmerProduct.objects.filter(status='available')
    carts = Cart.objects.filter(status='active').prefetch_related('items')
    orders = Order.objects.all()
    notifications = Notification.objects.filter(user__role='buyer').order_by('-created_at')

    return render(request, 'marketplace/buyer_dashboard.html', {
        'profile_form': profile_form, 'cart_form': cart_form,
        'buyers': buyers, 'offers': offers, 'carts': carts, 'orders': orders,
        'notifications': notifications
    })

def transporter_dashboard(request):
    if request.method == 'POST':
        profile_form = TransporterProfileForm(request.POST)
        if 'add_profile' in request.POST and profile_form.is_valid():
            profile_form.save()
            messages.success(request, "Transporter Profile created.")
            return redirect('transporter_dashboard')
        elif 'accept_delivery' in request.POST:
            delivery = get_object_or_404(Delivery, id=request.POST.get('delivery_id'))
            transporter = get_object_or_404(Transporter, id=request.POST.get('transporter_id'))
            delivery.transporter = transporter
            delivery.delivery_status = 'assigned'
            delivery.save()
            messages.success(request, f"Delivery {delivery.id} accepted.")
            return redirect('transporter_dashboard')
        elif 'update_delivery' in request.POST:
            delivery = get_object_or_404(Delivery, id=request.POST.get('delivery_id'))
            new_status = request.POST.get('new_status')
            delivery.delivery_status = new_status
            delivery.save()
            if new_status == 'delivered':
                order = delivery.order
                order.status = 'delivered'
                order.save()
            messages.success(request, f"Delivery status updated to {new_status}.")
            return redirect('transporter_dashboard')
        elif 'mark_read_id' in request.POST:
            notif = get_object_or_404(Notification, id=request.POST.get('mark_read_id'))
            notif.is_read = True
            notif.save()
            messages.success(request, "Notification marked as read.")
            return redirect('transporter_dashboard')
    else:
        profile_form = TransporterProfileForm()

    transporters = Transporter.objects.all()
    waiting_deliveries = Delivery.objects.filter(delivery_status='waiting')
    my_deliveries = Delivery.objects.exclude(delivery_status__in=['waiting', 'delivered', 'cancelled'])
    notifications = Notification.objects.filter(user__role='transporter').order_by('-created_at')

    return render(request, 'marketplace/transporter_dashboard.html', {
        'profile_form': profile_form, 'transporters': transporters,
        'waiting_deliveries': waiting_deliveries, 'my_deliveries': my_deliveries,
        'notifications': notifications
    })

def create_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        user_id = request.POST.get('user_id')
        if form.is_valid() and user_id:
            user = get_object_or_404(User, id=user_id)
            complaint = form.save(commit=False)
            complaint.user = user
            complaint.save()
            messages.success(request, "Complaint submitted successfully.")
            return redirect('create_complaint')
        elif not user_id:
            messages.error(request, "Please select an acting user.")
    else:
        form = ComplaintForm()
        
    users = User.objects.all()
    return render(request, 'marketplace/create_complaint.html', {
        'form': form, 'users': users
    })

def ministry_complaints(request):
    if request.method == 'POST' and 'update_status' in request.POST:
        complaint_id = request.POST.get('complaint_id')
        new_status = request.POST.get('new_status')
        if complaint_id and new_status:
            complaint = get_object_or_404(Complaint, id=complaint_id)
            complaint.status = new_status
            complaint.save()
            messages.success(request, f"Complaint #{complaint.id} status updated to {new_status}.")
        return redirect('ministry_complaints')
        
    status_filter = request.GET.get('status')
    if status_filter:
        complaints = Complaint.objects.filter(status=status_filter).order_by('-complaint_date')
    else:
        complaints = Complaint.objects.all().order_by('-complaint_date')
        
    return render(request, 'marketplace/ministry_complaints.html', {
        'complaints': complaints,
        'current_status': status_filter
    })
