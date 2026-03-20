from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User, Farmer, Buyer, Transporter, MinistryAdmin, Category, Product,
    FarmerProduct, OfficialPrice, Cart, CartItem, Order, OrderItem,
    Delivery, Review, Complaint, Notification, Farm, FireCapture
)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'full_name', 'role', 'status', 'is_staff')
    list_filter = ('role', 'status', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'full_name', 'phone')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('full_name', 'phone', 'address', 'role', 'status')}),
    )

@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = ('user', 'experience_years')
    search_fields = ('user__username', 'user__full_name')

@admin.register(Buyer)
class BuyerAdmin(admin.ModelAdmin):
    list_display = ('user',)
    search_fields = ('user__username', 'user__full_name')

@admin.register(Transporter)
class TransporterAdmin(admin.ModelAdmin):
    list_display = ('user', 'vehicle_type', 'vehicle_number', 'availability')
    list_filter = ('availability', 'vehicle_type')
    search_fields = ('user__username', 'vehicle_number')
    
@admin.register(MinistryAdmin)
class MinistryAdminAdmin(admin.ModelAdmin):
    list_display = ('user',)
    search_fields = ('user__username', 'user__full_name')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)

@admin.register(FarmerProduct)
class FarmerProductAdmin(admin.ModelAdmin):
    list_display = ('product', 'farmer', 'quantity', 'price_per_kg', 'status', 'date_added')
    list_filter = ('status', 'date_added', 'product__category')
    search_fields = ('product__name', 'farmer__user__username')

@admin.register(OfficialPrice)
class OfficialPriceAdmin(admin.ModelAdmin):
    list_display = ('product', 'min_price', 'max_price', 'publication_date')
    list_filter = ('publication_date', 'product')

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('buyer', 'status', 'created_at')
    list_filter = ('status', 'created_at')

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'farmer_product', 'quantity', 'unit_price')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'total_amount', 'status', 'order_date')
    list_filter = ('status', 'order_date')
    search_fields = ('buyer__user__username',)

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'farmer_product', 'quantity', 'unit_price', 'subtotal')
    search_fields = ('order__id', 'farmer_product__product__name')

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ('order', 'transporter', 'delivery_status', 'assigned_at', 'delivered_at')
    list_filter = ('delivery_status',)
    search_fields = ('order__id', 'transporter__user__username')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('buyer', 'farmer_product', 'rating', 'review_date')
    list_filter = ('rating', 'review_date')
    search_fields = ('buyer__user__username', 'farmer_product__product__name')

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'status', 'complaint_date')
    list_filter = ('status', 'complaint_date')
    search_fields = ('user__username', 'subject')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__username', 'title')

@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ('name', 'farmer', 'location', 'area')
    search_fields = ('name', 'farmer__user__username')

@admin.register(FireCapture)
class FireCaptureAdmin(admin.ModelAdmin):
    list_display = ('location', 'farmer', 'alert_level', 'status', 'capture_date')
    list_filter = ('status', 'alert_level', 'capture_date')
    search_fields = ('location', 'farmer__user__username')
