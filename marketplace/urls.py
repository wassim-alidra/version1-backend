from django.urls import path
from . import views, ui_views

urlpatterns = [
    # UI Testing Endpoints
    path('', ui_views.home, name='home'),
    path('test/create-user/', ui_views.test_create_user, name='test_create_user'),
    path('test/ministry/', ui_views.ministry_dashboard, name='ministry_dashboard'),
    path('test/farmer/', ui_views.farmer_dashboard, name='farmer_dashboard'),
    path('test/buyer/', ui_views.buyer_dashboard, name='buyer_dashboard'),
    path('test/transporter/', ui_views.transporter_dashboard, name='transporter_dashboard'),
    path('test/complaint/create/', ui_views.create_complaint, name='create_complaint'),
    path('test/ministry/complaints/', ui_views.ministry_complaints, name='ministry_complaints'),

    # JSON API Endpoints (previously created)
    path('health/', views.health_check, name='health_check'),
    path('products/', views.product_list, name='product_list'),
    path('farmer-products/', views.farmer_product_list, name='farmer_product_list'),
    
    # Order flow
    path('orders/create/', views.create_order, name='create_order'),
    path('orders/buyer/', views.buyer_orders, name='buyer_orders'),
    path('orders/farmer/', views.farmer_incoming_orders, name='farmer_incoming_orders'),
    path('orders/accept/', views.accept_order, name='accept_order'),
    path('orders/reject/', views.reject_order, name='reject_order'),
    
    # Delivery flow
    path('deliveries/available/', views.available_deliveries, name='available_deliveries'),
    path('deliveries/accept/', views.accept_delivery, name='accept_delivery'),
    path('deliveries/update/', views.update_delivery_status, name='update_delivery_status'),
    path('deliveries/track/', views.track_delivery, name='track_delivery'),
]
