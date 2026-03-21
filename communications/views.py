from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Complaint, Notification
from .serializers import ComplaintSerializer, NotificationSerializer

def admin_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'admin':
            messages.error(request, "Access denied. Ministry Admin privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def buyer_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'buyer':
            messages.error(request, "Access denied. Buyer privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@admin_required
def admin_complaint_list(request):
    complaints = Complaint.objects.all().order_by('-complaint_date')
    return render(request, 'communications/admin/complaint_list.html', {'complaints': complaints})

@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    # Mark all as read when viewed? (Optional, but good for UX)
    notifications.update(is_read=True)
    return render(request, 'communications/notification_list.html', {'notifications': notifications})

@buyer_required
def buyer_complaint_create(request):
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        Complaint.objects.create(user=request.user, subject=subject, message=message)
        messages.success(request, "Your complaint has been submitted and will be reviewed by the Ministry.")
        return redirect('buyer_order_list')
    return render(request, 'communications/buyer/complaint_form.html')
from users.permissions import IsMinistryAdmin
from users.models import User

class ComplaintViewSet(viewsets.ModelViewSet):
    queryset = Complaint.objects.all()
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return self.queryset.order_by('-complaint_date')
        return self.queryset.filter(user=self.request.user).order_by('-complaint_date')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        
    @action(detail=True, methods=['patch'], permission_classes=[IsMinistryAdmin])
    def update_status(self, request, pk=None):
        complaint = self.get_object()
        new_status = request.data.get('status')
        if new_status in dict(Complaint.STATUS_CHOICES):
            complaint.status = new_status
            complaint.save()
            return Response({'status': 'Complaint updated'})
        return Response({'error': 'Invalid status'}, status=400)

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return self.queryset.order_by('-created_at')
        return self.queryset.filter(user=self.request.user).order_by('-created_at')

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        if notif.user != request.user and request.user.role != 'admin':
            return Response({'detail': 'Not allowed'}, status=403)
        notif.is_read = True
        notif.save()
        return Response({'status': 'marked as read'})

    @action(detail=False, methods=['post'], permission_classes=[IsMinistryAdmin])
    def broadcast(self, request):
        target_type = request.data.get('target_type')
        title = request.data.get('title')
        message = request.data.get('message')
        specific_user_id = request.data.get('specific_user_id')
        
        users_to_notify = []
        if target_type == 'all':
            users_to_notify = User.objects.all()
        elif target_type == 'farmers':
            users_to_notify = User.objects.filter(role='farmer')
        elif target_type == 'specific' and specific_user_id:
            try:
                users_to_notify = [User.objects.get(id=specific_user_id)]
            except User.DoesNotExist:
                return Response({'error': 'User not found'}, status=404)
                
        for u in users_to_notify:
            Notification.objects.create(user=u, title=title, message=message)
            
        return Response({'status': f'Sent to {len(users_to_notify)} users'})
