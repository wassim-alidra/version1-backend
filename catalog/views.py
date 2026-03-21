from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, Product, FarmerProduct, OfficialPrice, Review
from .serializers import (
    CategorySerializer, ProductSerializer, FarmerProductSerializer, 
    OfficialPriceSerializer, ReviewSerializer
)
from rest_framework import viewsets, permissions
from users.permissions import IsMinistryAdmin, IsFarmer, IsOwnerOrAdmin

# Helper for Admin only access in templates
def admin_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'admin':
            messages.error(request, "Access denied. Ministry Admin privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# Helper for Buyer only access in templates
def buyer_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'buyer':
            messages.error(request, "Access denied. Buyer privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# Helper for Farmer only access in templates
def farmer_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'farmer':
            messages.error(request, "Access denied. Farmer privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# Web-based Admin Views
@admin_required
def admin_category_list(request):
    categories = Category.objects.all()
    return render(request, 'catalog/admin/category_list.html', {'categories': categories})

@admin_required
def admin_category_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        Category.objects.create(name=name, description=description)
        messages.success(request, f"Category '{name}' created successfully.")
        return redirect('admin_category_list')
    return render(request, 'catalog/admin/category_form.html')

@admin_required
def admin_product_list(request):
    products = Product.objects.all()
    return render(request, 'catalog/admin/product_list.html', {'products': products})

@admin_required
def admin_product_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        category_id = request.POST.get('category')
        category = get_object_or_404(Category, id=category_id)
        Product.objects.create(name=name, description=description, category=category)
        messages.success(request, f"Official Product '{name}' added to {category.name}.")
        return redirect('admin_product_list')
    categories = Category.objects.all()
    return render(request, 'catalog/admin/product_form.html', {'categories': categories})

# Web-based Farmer Views
@farmer_required
def farmer_product_list(request):
    products = FarmerProduct.objects.filter(farmer=request.user.farmer_profile)
    return render(request, 'catalog/farmer/product_list.html', {'products': products})

@farmer_required
def farmer_product_create(request):
    if request.method == 'POST':
        product_id = request.POST.get('product')
        quantity = request.POST.get('quantity')
        price_per_kg = request.POST.get('price_per_kg')
        
        official_product = get_object_or_404(Product, id=product_id)
        
        FarmerProduct.objects.create(
            farmer=request.user.farmer_profile,
            product=official_product,
            quantity=quantity,
            price_per_kg=price_per_kg
        )
        messages.success(request, f"Offer for {official_product.name} created successfully.")
        return redirect('farmer_product_list')
    
    official_products = Product.objects.all()
    return render(request, 'catalog/farmer/product_form.html', {'official_products': official_products})

# Web-based Buyer Views
@login_required
def marketplace(request):
    offers = FarmerProduct.objects.filter(status='available').select_related('product', 'farmer__user', 'product__category')
    return render(request, 'catalog/marketplace.html', {'offers': offers})

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsMinistryAdmin()]
        return [permissions.IsAuthenticated()]

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsMinistryAdmin()]
        return [permissions.IsAuthenticated()]

class FarmerProductViewSet(viewsets.ModelViewSet):
    queryset = FarmerProduct.objects.all()
    serializer_class = FarmerProductSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsFarmer(), IsOwnerOrAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        # Auto-assign the farmer based on the logged-in user
        serializer.save(farmer=self.request.user.farmer_profile)

class OfficialPriceViewSet(viewsets.ModelViewSet):
    queryset = OfficialPrice.objects.all()
    serializer_class = OfficialPriceSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsMinistryAdmin()]
        return [permissions.IsAuthenticated()]

class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsOwnerOrAdmin()]
        return [permissions.IsAuthenticated()]
        
    def perform_create(self, serializer):
        serializer.save(buyer=self.request.user.buyer_profile)
