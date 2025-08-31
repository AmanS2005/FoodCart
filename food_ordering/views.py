from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import login, logout
from django.utils import timezone
from datetime import datetime, timedelta
from mongoengine.queryset.visitor import Q
from .models import User, Category, FoodItem, Order, OrderItem, Review, Cart
from .serializers import (
    UserSerializer, UserRegistrationSerializer, CategorySerializer, FoodItemSerializer,
    OrderSerializer, ReviewSerializer, CartSerializer
)

class CustomIsAuthenticated(permissions.BasePermission):
    def has_permission(self, request, view):
        user_id = request.session.get('user_id')
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                request.user = user  # Set user for compatibility
                return True
            except User.DoesNotExist:
                return False
        return False

class AuthView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response({'error': 'Email and password are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(email=email)
            # For now, we'll use a simple password check
            # In production, you should use proper password hashing
            if user.password == password and user.is_active:  # This is simplified - use proper auth
                # Create a simple session for the user
                request.session['user_id'] = str(user.id)
                request.session.set_expiry(86400)  # 24 hours
                serializer = UserSerializer(user)
                return Response(serializer.data)
            else:
                return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        except User.DoesNotExist:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # Create a simple session for the user
            request.session['user_id'] = str(user.id)
            return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LogoutView(APIView):
    def post(self, request):
        # Clear the user session
        if 'user_id' in request.session:
            del request.session['user_id']
        request.session.flush()  # Clear all session data
        return Response({'message': 'Logged out successfully'})

class SessionCheckView(APIView):
    def get(self, request):
        user_id = request.session.get('user_id')
        print(f"SessionCheckView - user_id from session: {user_id}")
        print(f"SessionCheckView - session keys: {list(request.session.keys())}")
        
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                print(f"SessionCheckView - User found: {user.email}, is_admin: {user.is_admin}")
                if user.is_active:
                    # Extend session expiry when user is active
                    request.session.set_expiry(86400)  # 24 hours
                    return Response(UserSerializer(user).data)
                else:
                    # Only clear session for inactive user
                    print("SessionCheckView - User is inactive, clearing session")
                    if 'user_id' in request.session:
                        del request.session['user_id']
                    return Response({'error': 'User account is inactive'}, status=status.HTTP_401_UNAUTHORIZED)
            except User.DoesNotExist:
                # Only clear invalid session
                print(f"SessionCheckView - User with id {user_id} not found")
                if 'user_id' in request.session:
                    del request.session['user_id']
                return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        else:
            print("SessionCheckView - No user_id in session")
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

class CategoryViewSet(viewsets.ViewSet):
    permission_classes = [CustomIsAuthenticated]
    
    @property
    def queryset(self):
        return Category.objects.all()
    
    def list(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):
        try:
            category = Category.objects.get(id=pk)
            serializer = CategorySerializer(category)
            return Response(serializer.data)
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def create(self, request):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            category = serializer.save()
            return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        try:
            category = Category.objects.get(id=pk)
            serializer = CategorySerializer(category, data=request.data)
            if serializer.is_valid():
                category = serializer.save()
                return Response(CategorySerializer(category).data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def destroy(self, request, pk=None):
        try:
            category = Category.objects.get(id=pk)
            category.delete()
            return Response({'message': 'Category deleted successfully'})
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

class FoodItemViewSet(viewsets.ViewSet):
    permission_classes = [CustomIsAuthenticated]
    
    @property
    def queryset(self):
        return FoodItem.objects.filter(available=True)
    
    def list(self, request):
        queryset = FoodItem.objects.filter(available=True)
        category = request.query_params.get('category', None)
        search = request.query_params.get('search', None)
        
        if category:
            queryset = queryset.filter(category__name__icontains=category)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )
        
        serializer = FoodItemSerializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):
        try:
            food_item = FoodItem.objects.get(id=pk)
            serializer = FoodItemSerializer(food_item)
            return Response(serializer.data)
        except FoodItem.DoesNotExist:
            return Response({'error': 'Food item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def create(self, request):
        serializer = FoodItemSerializer(data=request.data)
        if serializer.is_valid():
            food_item = serializer.save()
            return Response(FoodItemSerializer(food_item).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        try:
            food_item = FoodItem.objects.get(id=pk)
            serializer = FoodItemSerializer(food_item, data=request.data)
            if serializer.is_valid():
                food_item = serializer.save()
                return Response(FoodItemSerializer(food_item).data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except FoodItem.DoesNotExist:
            return Response({'error': 'Food item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def destroy(self, request, pk=None):
        try:
            food_item = FoodItem.objects.get(id=pk)
            food_item.delete()
            return Response({'message': 'Food item deleted successfully'})
        except FoodItem.DoesNotExist:
            return Response({'error': 'Food item not found'}, status=status.HTTP_404_NOT_FOUND)

class OrderViewSet(viewsets.ViewSet):
    permission_classes = [CustomIsAuthenticated]
    
    @property
    def queryset(self):
        return Order.objects.all()
    
    def list(self, request):
        # Get user from session
        user_id = request.session.get('user_id')
        print(f"OrderViewSet.list - user_id from session: {user_id}")
        
        if not user_id:
            print("OrderViewSet.list - No user_id in session")
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            print(f"OrderViewSet.list - User found: {user.email}, is_admin: {user.is_admin}")
            
            if user.is_admin:
                # Admin can see all orders
                try:
                    orders = Order.objects.all().order_by('-created_at')
                    print(f"OrderViewSet.list - Admin user, found {orders.count()} orders")
                except Exception as e:
                    print(f"OrderViewSet.list - Error fetching all orders: {str(e)}")
                    # If there are DBRef issues, try to get orders with valid users only
                    orders = []
                    all_orders = Order.objects.all()
                    for order in all_orders:
                        try:
                            # Test if user reference is valid
                            if order.user:
                                orders.append(order)
                        except Exception as user_error:
                            print(f"OrderViewSet.list - Skipping order {order.id} due to invalid user reference: {str(user_error)}")
                            continue
                    print(f"OrderViewSet.list - After filtering, found {len(orders)} valid orders")
            else:
                # Regular users can only see their own orders
                try:
                    orders = Order.objects.filter(user=user).order_by('-created_at')
                    print(f"OrderViewSet.list - Regular user, found {orders.count()} orders")
                except Exception as e:
                    print(f"OrderViewSet.list - Error fetching user orders: {str(e)}")
                    orders = []
            
            # Serialize orders with error handling
            serialized_orders = []
            for order in orders:
                try:
                    serializer = OrderSerializer(order)
                    serialized_orders.append(serializer.data)
                except Exception as serialization_error:
                    print(f"OrderViewSet.list - Error serializing order {order.id}: {str(serialization_error)}")
                    continue
            
            print(f"OrderViewSet.list - Successfully serialized {len(serialized_orders)} orders")
            return Response(serialized_orders)
        except User.DoesNotExist:
            print(f"OrderViewSet.list - User with id {user_id} not found")
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            print(f"OrderViewSet.list - Exception: {str(e)}")
            return Response({'error': 'Failed to fetch orders'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def retrieve(self, request, pk=None):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            order = Order.objects.get(id=pk)
            
            # Check if user has permission to view this order
            if not user.is_admin and order.user.id != user.id:
                return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
            
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return Response({'error': 'Failed to fetch order'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def place_order(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        
        cart_items = Cart.objects.filter(user=user)
        if not cart_items:
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
        
        total_amount = sum(item.food_item.price * item.quantity for item in cart_items)
        
        # Create order items
        order_items = []
        for cart_item in cart_items:
            order_item = OrderItem(
                food_item=cart_item.food_item,
                quantity=cart_item.quantity,
                price=cart_item.food_item.price
            )
            order_items.append(order_item)
        
        order = Order(
            user=user,
            items=order_items,
            total_amount=total_amount,
            delivery_address=request.data.get('delivery_address'),
            phone=request.data.get('phone')
        )
        order.save()
        
        # Clear cart
        cart_items.delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            if not user.is_admin:
                return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
            
            order = Order.objects.get(id=pk)
            new_status = request.data.get('status')
            if new_status in dict(Order.STATUS_CHOICES):
                order.status = new_status
                order.save()
                return Response(OrderSerializer(order).data)
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return Response({'error': 'Failed to update order status'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def search_by_number(self, request):
        order_number = request.query_params.get('order_number')
        if not order_number:
            return Response({'error': 'Order number is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            order = Order.objects.get(order_number=order_number)
            
            # Check if user has permission to view this order
            if not user.is_admin and order.user.id != user.id:
                return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
            
            return Response(OrderSerializer(order).data)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return Response({'error': 'Failed to search order'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CartViewSet(viewsets.ViewSet):
    permission_classes = [CustomIsAuthenticated]
    
    @property
    def queryset(self):
        return Cart.objects.all()
    
    def list(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            cart_items = Cart.objects.filter(user=user)
            serializer = CartSerializer(cart_items, many=True)
            return Response(serializer.data)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
    
    def create(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            serializer = CartSerializer(data=request.data)
            if serializer.is_valid():
                cart_item = serializer.save(user=user)
                return Response(CartSerializer(cart_item).data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
    
    def update(self, request, pk=None):
        try:
            cart_item = Cart.objects.get(id=pk)
            serializer = CartSerializer(cart_item, data=request.data)
            if serializer.is_valid():
                cart_item = serializer.save()
                return Response(CartSerializer(cart_item).data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def destroy(self, request, pk=None):
        try:
            cart_item = Cart.objects.get(id=pk)
            cart_item.delete()
            return Response({'message': 'Cart item deleted successfully'})
        except Cart.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['delete'])
    def clear_cart(self, request):
        user_id = request.session.get('user_id')
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                Cart.objects.filter(user=user).delete()
                return Response({'message': 'Cart cleared successfully'})
            except User.DoesNotExist:
                pass
        return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)

class ReviewViewSet(viewsets.ViewSet):
    permission_classes = [CustomIsAuthenticated]
    
    @property
    def queryset(self):
        return Review.objects.all()
    
    def list(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            reviews = Review.objects.filter(user=user)
            serializer = ReviewSerializer(reviews, many=True)
            return Response(serializer.data)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
    
    def create(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            serializer = ReviewSerializer(data=request.data)
            if serializer.is_valid():
                review = serializer.save(user=user)
                return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
    
    def update(self, request, pk=None):
        try:
            review = Review.objects.get(id=pk)
            serializer = ReviewSerializer(review, data=request.data)
            if serializer.is_valid():
                review = serializer.save()
                return Response(ReviewSerializer(review).data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def destroy(self, request, pk=None):
        try:
            review = Review.objects.get(id=pk)
            review.delete()
            return Response({'message': 'Review deleted successfully'})
        except Review.DoesNotExist:
            return Response({'error': 'Review not found'}, status=status.HTTP_404_NOT_FOUND)

class AdminDashboardView(APIView):
    permission_classes = [CustomIsAuthenticated]
    
    def get(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
            if not user.is_admin:
                return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        
        today = timezone.now().date()
        last_week = today - timedelta(days=7)
        
        stats = {
            'total_categories': Category.objects.count(),
            'total_food_items': FoodItem.objects.count(),
            'total_users': User.objects.filter(is_admin=False).count(),
            'total_orders': Order.objects.count(),
            'new_orders': Order.objects.filter(status='not_confirmed').count(),
            'confirmed_orders': Order.objects.filter(status='confirmed').count(),
            'delivered_orders': Order.objects.filter(status='delivered').count(),
            'today_orders': Order.objects.filter(created_at__gte=today).count(),
            'week_orders': Order.objects.filter(created_at__gte=last_week).count(),
            'total_revenue': sum(order.total_amount for order in Order.objects.filter(status='delivered')),
        }
        
        return Response(stats)

class PlaceOrderView(APIView):
    permission_classes = [CustomIsAuthenticated]
    
    def post(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'User not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
        
        cart_items = Cart.objects.filter(user=user)
        if not cart_items:
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
        
        total_amount = sum(item.food_item.price * item.quantity for item in cart_items)
        
        # Create order items
        order_items = []
        for cart_item in cart_items:
            order_item = OrderItem(
                food_item=cart_item.food_item,
                quantity=cart_item.quantity,
                price=cart_item.food_item.price
            )
            order_items.append(order_item)
        
        order = Order(
            user=user,
            items=order_items,
            total_amount=total_amount,
            delivery_address=request.data.get('delivery_address'),
            phone=request.data.get('phone')
        )
        order.save()
        
        # Clear cart
        cart_items.delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
