from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FarmViewSet, FireCaptureViewSet

router = DefaultRouter()
router.register(r'farms', FarmViewSet, basename='farm')
router.register(r'fire-captures', FireCaptureViewSet, basename='firecapture')

urlpatterns = [
    path('', include(router.urls)),
]
