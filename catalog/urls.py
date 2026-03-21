from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet, ProductViewSet, FarmerProductViewSet, 
    OfficialPriceViewSet, ReviewViewSet
)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'farmer-products', FarmerProductViewSet, basename='farmerproduct')
router.register(r'official-prices', OfficialPriceViewSet, basename='officialprice')
router.register(r'reviews', ReviewViewSet, basename='review')

urlpatterns = [
    path('', include(router.urls)),
]
