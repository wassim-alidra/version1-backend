from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    UserViewSet, UserRegistrationView, FarmerViewSet, 
    BuyerViewSet, TransporterViewSet, MinistryAdminViewSet
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'farmers', FarmerViewSet, basename='farmer')
router.register(r'buyers', BuyerViewSet, basename='buyer')
router.register(r'transporters', TransporterViewSet, basename='transporter')
router.register(r'ministry', MinistryAdminViewSet, basename='ministry')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
