from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('packages/<int:pk>/', views.package_detail, name='package_detail'),
    path('packages/<int:pk>/book/', views.create_booking, name='create_booking'),
    path('bookings/', views.booking_list, name='booking_list'),
    path('bookings/<int:pk>/cancel/', views.booking_cancel, name='booking_cancel'),

    # Auth
    path('register/', views.register, name='register'),

    # Agent / staff
    path('agent/packages/', views.agent_package_list, name='agent_package_list'),
    path('agent/packages/create/', views.agent_package_create, name='agent_package_create'),
    path('agent/packages/<int:pk>/edit/', views.agent_package_update, name='agent_package_update'),
    path('agent/packages/<int:pk>/delete/', views.agent_package_delete, name='agent_package_delete'),
    
    # Agent / staff - bookings
    path('agent/bookings/', views.agent_booking_list, name='agent_booking_list'),
    path('agent/bookings/<int:pk>/update-status/', views.agent_booking_update_status, name='agent_booking_update_status'),


    # API endpoints
    path('api/packages/', views.api_packages, name='api_packages'),
    path('api/my-bookings/', views.api_my_bookings, name='api_my_bookings'),
]
