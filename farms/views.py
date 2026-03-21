from rest_framework import viewsets, permissions
from .models import Farm, FireCapture
from .serializers import FarmSerializer, FireCaptureSerializer
from users.permissions import IsFarmer, IsOwnerOrAdmin

class FarmViewSet(viewsets.ModelViewSet):
    queryset = Farm.objects.all()
    serializer_class = FarmSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsFarmer(), IsOwnerOrAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(farmer=self.request.user.farmer_profile)

class FireCaptureViewSet(viewsets.ModelViewSet):
    queryset = FireCapture.objects.all()
    serializer_class = FireCaptureSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsFarmer(), IsOwnerOrAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(farmer=self.request.user.farmer_profile)
