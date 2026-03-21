from rest_framework import serializers
from .models import Delivery
from orders.serializers import OrderSerializer
from users.serializers import TransporterSerializer

class DeliverySerializer(serializers.ModelSerializer):
    order_details = OrderSerializer(source='order', read_only=True)
    transporter_details = TransporterSerializer(source='transporter', read_only=True)

    class Meta:
        model = Delivery
        fields = '__all__'
        read_only_fields = ['order']
