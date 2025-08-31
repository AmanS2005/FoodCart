from django.core.management.base import BaseCommand
from food_ordering.models import User, Category, FoodItem, Order, OrderItem
from datetime import datetime

class Command(BaseCommand):
    help = 'Create a test order for admin panel testing'

    def handle(self, *args, **options):
        try:
            # Get or create a test user
            try:
                user = User.objects.get(email='test@example.com')
            except User.DoesNotExist:
                user = User(
                    username='testuser',
                    email='test@example.com',
                    password='testpass123',
                    first_name='Test',
                    last_name='User',
                    phone='1234567890',
                    address='123 Test Street, Test City',
                    is_admin=False
                )
                user.save()

            # Get or create a test category
            try:
                category = Category.objects.get(name='Test Category')
            except Category.DoesNotExist:
                category = Category(
                    name='Test Category',
                    image='https://via.placeholder.com/300x200'
                )
                category.save()

            # Get or create test food items
            try:
                food_item1 = FoodItem.objects.get(name='Test Pizza')
            except FoodItem.DoesNotExist:
                food_item1 = FoodItem(
                    name='Test Pizza',
                    description='A delicious test pizza',
                    price=180,  # Realistic price
                    image='https://via.placeholder.com/300x200',
                    category=category,
                    available=True
                )
                food_item1.save()

            try:
                food_item2 = FoodItem.objects.get(name='Test Burger')
            except FoodItem.DoesNotExist:
                food_item2 = FoodItem(
                    name='Test Burger',
                    description='A tasty test burger',
                    price=140,  # Realistic price
                    image='https://via.placeholder.com/300x200',
                    category=category,
                    available=True
                )
                food_item2.save()

            # Create test order items
            order_item1 = OrderItem(
                food_item=food_item1,
                quantity=2,
                price=food_item1.price
            )

            order_item2 = OrderItem(
                food_item=food_item2,
                quantity=1,
                price=food_item2.price
            )

            # Create test order
            total_amount = (order_item1.quantity * order_item1.price) + (order_item2.quantity * order_item2.price)
            
            order = Order(
                user=user,
                items=[order_item1, order_item2],
                total_amount=total_amount,
                status='not_confirmed',  # This will show as pending in admin
                delivery_address='123 Test Street, Test City',
                phone='1234567890'
            )
            order.save()

            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully created test order: {order.order_number} with status: {order.status}'
                )
            )
            self.stdout.write(f'Order total: ₹{order.total_amount}')
            self.stdout.write(f'Items: {len(order.items)}')

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error creating test order: {str(e)}')
            ) 