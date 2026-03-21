from rest_framework import serializers
from .models import Farm, FireCapture

class FarmSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farm
        fields = '__all__'
        read_only_fields = ['farmer']

class FireCaptureSerializer(serializers.ModelSerializer):
    class Meta:
        model = FireCapture
        fields = '__all__'
        read_only_fields = ['farmer', 'capture_date']
