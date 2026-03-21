from rest_framework import serializers
from .models import Cart, CartItem, Order, OrderItem
from catalog.serializers import FarmerProductSerializer

class CartItemSerializer(serializers.ModelSerializer):
    farmer_product_details = FarmerProductSerializer(source='farmer_product', read_only=True)
    
    class Meta:
        model = CartItem
        fields = '__all__'
        read_only_fields = ['cart', 'unit_price']

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    buyer_name = serializers.CharField(source='buyer.user.username', read_only=True)

    class Meta:
        model = Cart
        fields = '__all__'
        read_only_fields = ['buyer', 'created_at', 'status']

class OrderItemSerializer(serializers.ModelSerializer):
    farmer_product_details = FarmerProductSerializer(source='farmer_product', read_only=True)

    class Meta:
        model = OrderItem
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    buyer_name = serializers.CharField(source='buyer.user.username', read_only=True)

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['buyer', 'order_date', 'total_amount']
