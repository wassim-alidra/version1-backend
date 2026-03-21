from rest_framework import serializers
from .models import User, Farmer, Buyer, Transporter, MinistryAdmin

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'full_name', 'phone', 'address', 'status', 'role']
        read_only_fields = ['role', 'status']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'full_name', 'phone', 'address', 'role']
        
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        # Auto-create the correct profile based on role
        if user.role == 'farmer':
            Farmer.objects.create(user=user)
        elif user.role == 'buyer':
            Buyer.objects.create(user=user)
        elif user.role == 'transporter':
            Transporter.objects.create(user=user)
        return user

class FarmerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Farmer
        fields = ['id', 'user', 'experience_years']

class BuyerSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Buyer
        fields = ['id', 'user']

class TransporterSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Transporter
        fields = ['id', 'user', 'vehicle_type', 'vehicle_number', 'availability']

class MinistryAdminSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = MinistryAdmin
        fields = ['id', 'user']
