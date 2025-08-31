from django.urls import path
from .views import (
    AuthView, RegisterView, LogoutView, SessionCheckView, CategoryViewSet, FoodItemViewSet,
    OrderViewSet, CartViewSet, ReviewViewSet,
    AdminDashboardView, PlaceOrderView
)

urlpatterns = [
    # Authentication
    path('auth/login/', AuthView.as_view(), name='login'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/session/', SessionCheckView.as_view(), name='session-check'),
    
    # Admin endpoints
    path('admin/dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    
    # Categories
    path('categories/', CategoryViewSet.as_view({'get': 'list', 'post': 'create'}), name='category-list'),
    path('categories/<str:pk>/', CategoryViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}), name='category-detail'),
    
    # Food Items
    path('food-items/', FoodItemViewSet.as_view({'get': 'list', 'post': 'create'}), name='food-item-list'),
    path('food-items/<str:pk>/', FoodItemViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}), name='food-item-detail'),
    
    # Orders - Specific routes first
    path('orders/place_order/', PlaceOrderView.as_view(), name='place-order'),
    path('orders/search_by_number/', OrderViewSet.as_view({'get': 'search_by_number'}), name='search-order'),
    path('orders/<str:pk>/update_status/', OrderViewSet.as_view({'patch': 'update_status'}), name='update-order-status'),
    path('orders/<str:pk>/', OrderViewSet.as_view({'get': 'retrieve'}), name='order-detail'),
    path('orders/', OrderViewSet.as_view({'get': 'list'}), name='order-list'),
    
    # Cart
    path('cart/clear_cart/', CartViewSet.as_view({'delete': 'clear_cart'}), name='clear-cart'),
    path('cart/<str:pk>/', CartViewSet.as_view({'put': 'update', 'delete': 'destroy'}), name='cart-detail'),
    path('cart/', CartViewSet.as_view({'get': 'list', 'post': 'create'}), name='cart-list'),
    
    # Reviews
    path('reviews/<str:pk>/', ReviewViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}), name='review-detail'),
    path('reviews/', ReviewViewSet.as_view({'get': 'list', 'post': 'create'}), name='review-list'),
] 