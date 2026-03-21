from rest_framework import permissions

class IsMinistryAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'admin')

class IsFarmer(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'farmer')

class IsBuyer(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'buyer')

class IsTransporter(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'transporter')

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to edit it.
    Assumes the model instance has an `user`, `farmer`, or `buyer` attribute.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
            
        # Handle different relation types gracefully
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'farmer') and hasattr(obj.farmer, 'user'):
            return obj.farmer.user == request.user
        elif hasattr(obj, 'buyer') and hasattr(obj.buyer, 'user'):
            return obj.buyer.user == request.user
        elif hasattr(obj, 'transporter') and hasattr(obj.transporter, 'user'):
            return getattr(obj.transporter, 'user', None) == request.user
            
        return False
