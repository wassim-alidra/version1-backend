from django.contrib import admin
from django.urls import path, include
from users.views import (
    login_view, register_view, logout_view, dashboard_view,
    admin_dashboard, farmer_dashboard, buyer_dashboard, transporter_dashboard
)
from catalog.views import (
    admin_category_list, admin_category_create,
    admin_product_list, admin_product_create,
    farmer_product_list, farmer_product_create,
    marketplace
)
from orders.views import (
    farmer_order_list, farmer_order_update,
    cart_view, add_to_cart, place_order, buyer_order_list
)
from deliveries.views import (
    transporter_mission_board, transporter_accept_mission, transporter_update_status
)
from communications.views import admin_complaint_list, buyer_complaint_create, notification_list

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Web Routes
    path('', dashboard_view, name='dashboard'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    
    # Role-based Dashboards
    path('dashboard/admin/', admin_dashboard, name='admin_dashboard'),
    path('dashboard/farmer/', farmer_dashboard, name='farmer_dashboard'),
    path('dashboard/buyer/', buyer_dashboard, name='buyer_dashboard'),
    path('dashboard/transporter/', transporter_dashboard, name='transporter_dashboard'),
    path('dashboard/transporter/missions/', transporter_mission_board, name='transporter_mission_board'),
    path('dashboard/transporter/missions/accept/<int:delivery_id>/', transporter_accept_mission, name='transporter_accept_mission'),
    path('dashboard/transporter/missions/update/<int:delivery_id>/<str:new_status>/', transporter_update_status, name='transporter_update_status'),
    
    # Catalog Management (Admin)
    path('dashboard/admin/categories/', admin_category_list, name='admin_category_list'),
    path('dashboard/admin/categories/create/', admin_category_create, name='admin_category_create'),
    path('dashboard/admin/products/', admin_product_list, name='admin_product_list'),
    path('dashboard/admin/products/create/', admin_product_create, name='admin_product_create'),

    # Farmer Management
    path('dashboard/farmer/my-offers/', farmer_product_list, name='farmer_product_list'),
    path('dashboard/farmer/my-offers/create/', farmer_product_create, name='farmer_product_create'),
    path('dashboard/farmer/orders/', farmer_order_list, name='farmer_order_list'),
    path('dashboard/farmer/orders/<int:order_id>/<str:action>/', farmer_order_update, name='farmer_order_update'),
    
    # Buyer Management
    path('marketplace/', marketplace, name='marketplace'),
    path('cart/', cart_view, name='cart_view'),
    path('cart/add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/place-order/', place_order, name='place_order'),
    path('dashboard/buyer/order-history/', buyer_order_list, name='buyer_order_list'),
    path('dashboard/buyer/complaint/', buyer_complaint_create, name='buyer_complaint_create'),
    
    # Notifications (General)
    path('notifications/', notification_list, name='notification_list'),
    
    # Communications (Admin)
    path('dashboard/admin/complaints/', admin_complaint_list, name='admin_complaint_list'),
    
    # API Routes
    path('api/auth/', include('users.urls')),
    path('api/catalog/', include('catalog.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/deliveries/', include('deliveries.urls')),
    path('api/farms/', include('farms.urls')),
    path('api/communications/', include('communications.urls')),
]
