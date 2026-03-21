from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User, Farmer, Buyer, Transporter, MinistryAdmin
from .serializers import (
    UserSerializer, UserRegistrationSerializer, 
    FarmerSerializer, BuyerSerializer, 
    TransporterSerializer, MinistryAdminSerializer
)
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .permissions import IsMinistryAdmin

# Web-based Views
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'users/login.html')

def register_view(request):
    if request.method == 'POST':
        # Simple registration logic for the demo/site
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        role = request.POST.get('role')
        full_name = request.POST.get('full_name')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'users/register.html')

        user = User.objects.create_user(
            username=username, 
            password=password, 
            email=email,
            role=role,
            full_name=full_name
        )
        
        # Create profile based on role
        if role == 'farmer':
            Farmer.objects.create(user=user)
        elif role == 'buyer':
            Buyer.objects.create(user=user)
        elif role == 'transporter':
            Transporter.objects.create(user=user)
        elif role == 'admin':
            MinistryAdmin.objects.create(user=user)

        login(request, user)
        messages.success(request, f"Welcome, {full_name}!")
        return redirect('dashboard')

    return render(request, 'users/register.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard_view(request):
    role = request.user.role
    if role == 'admin':
        return redirect('admin_dashboard')
    elif role == 'farmer':
        return redirect('farmer_dashboard')
    elif role == 'buyer':
        return redirect('buyer_dashboard')
    elif role == 'transporter':
        return redirect('transporter_dashboard')
    return render(request, 'users/dashboard.html')

# Dashboard View Placeholders
@login_required
def admin_dashboard(request):
    return render(request, 'users/dashboards/admin.html')

@login_required
def farmer_dashboard(request):
    return render(request, 'users/dashboards/farmer.html')

@login_required
def buyer_dashboard(request):
    return render(request, 'users/dashboards/buyer.html')

@login_required
def transporter_dashboard(request):
    return render(request, 'users/dashboards/transporter.html')

class UserRegistrationView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return self.queryset
        # Non-admins only see themselves
        return self.queryset.filter(id=self.request.user.id)

class FarmerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Farmer.objects.all()
    serializer_class = FarmerSerializer
    permission_classes = [permissions.IsAuthenticated]

class BuyerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Buyer.objects.all()
    serializer_class = BuyerSerializer
    permission_classes = [permissions.IsAuthenticated]

class TransporterViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Transporter.objects.all()
    serializer_class = TransporterSerializer
    permission_classes = [permissions.IsAuthenticated]

class MinistryAdminViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MinistryAdmin.objects.all()
    serializer_class = MinistryAdminSerializer
    permission_classes = [IsMinistryAdmin]
