from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Delivery
from .serializers import DeliverySerializer

def transporter_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'transporter':
            messages.error(request, "Access denied. Transporter privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@transporter_required
def transporter_mission_board(request):
    # Available missions (waiting)
    available = Delivery.objects.filter(delivery_status='waiting', transporter__isnull=True).select_related('order__buyer__user')
    # My active missions
    my_missions = Delivery.objects.filter(transporter=request.user.transporter_profile).exclude(delivery_status='delivered').select_related('order__buyer__user')
    return render(request, 'deliveries/transporter/mission_board.html', {
        'available': available,
        'my_missions': my_missions
    })

@transporter_required
def transporter_accept_mission(request, delivery_id):
    delivery = get_object_or_404(Delivery, id=delivery_id, transporter__isnull=True)
    delivery.transporter = request.user.transporter_profile
    delivery.delivery_status = 'assigned'
    delivery.assigned_at = timezone.now()
    delivery.save()
    
    # Update order status
    delivery.order.status = 'preparing'
    delivery.order.save()
    
    messages.success(request, f"Mission for Order #{delivery.order.id} assigned to you.")
    return redirect('transporter_mission_board')

@transporter_required
def transporter_update_status(request, delivery_id, new_status):
    delivery = get_object_or_404(Delivery, id=delivery_id, transporter=request.user.transporter_profile)
    
    if new_status == 'in_transit':
        delivery.delivery_status = 'in_transit'
        delivery.picked_up_at = timezone.now()
        delivery.order.status = 'shipped'
    elif new_status == 'delivered':
        delivery.delivery_status = 'delivered'
        delivery.delivered_at = timezone.now()
        delivery.order.status = 'delivered'
    
    delivery.save()
    delivery.order.save()
    
    messages.success(request, f"Delivery status updated to {new_status.replace('_', ' ')}.")
    return redirect('transporter_mission_board')
from users.permissions import IsTransporter, IsOwnerOrAdmin

class DeliveryViewSet(viewsets.ModelViewSet):
    queryset = Delivery.objects.all()
    serializer_class = DeliverySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return self.queryset
        elif user.role == 'transporter':
            return self.queryset.filter(transporter__isnull=True) | self.queryset.filter(transporter__user=user)
        elif user.role == 'buyer':
            return self.queryset.filter(order__buyer__user=user)
        return self.queryset.none()

    @action(detail=True, methods=['post'], permission_classes=[IsTransporter])
    def update_status(self, request, pk=None):
        delivery = self.get_object()
        new_status = request.data.get('status')
        if new_status not in dict(Delivery.STATUS_CHOICES):
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Self assign logic
        if not delivery.transporter:
            delivery.transporter = request.user.transporter_profile
            
        if delivery.transporter.user != request.user:
            return Response({'detail': 'Not your delivery'}, status=status.HTTP_403_FORBIDDEN)

        delivery.delivery_status = new_status
        delivery.save()
        
        # Sync order status based on delivery
        if new_status == 'in_transit':
            delivery.order.status = 'shipped'
            delivery.order.save()
        elif new_status == 'delivered':
            delivery.order.status = 'delivered'
            delivery.order.save()
            
        return Response({'status': f'Delivery updated to {new_status}'})
