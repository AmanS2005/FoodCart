from django.core.management.base import BaseCommand
from food_ordering.models import User, Category, FoodItem
from datetime import datetime

class Command(BaseCommand):
    help = 'Populate the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Starting to populate database...')
        
        # Clear existing data
        self.stdout.write('Clearing existing data...')
        User.objects.all().delete()
        Category.objects.all().delete()
        FoodItem.objects.all().delete()
        
        # Create admin user
        self.stdout.write('Creating admin user...')
        try:
            admin_user = User.objects.get(email='admin@foodordering.com')
        except User.DoesNotExist:
            admin_user = User(
                username='admin',
                email='admin@foodordering.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                phone='1234567890',
                address='123 Admin Street',
                is_admin=True
            )
            admin_user.save()
        
        # Create regular user
        self.stdout.write('Creating regular user...')
        try:
            user = User.objects.get(email='user@foodordering.com')
        except User.DoesNotExist:
            user = User(
                username='user',
                email='user@foodordering.com',
                password='user123',
                first_name='Regular',
                last_name='User',
                phone='0987654321',
                address='456 User Avenue',
                is_admin=False
            )
            user.save()
        
        # Create categories
        self.stdout.write('Creating categories...')
        categories_data = [
            {
                'name': 'Pizza',
                'image': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?w=400&h=300&fit=crop'
            },
            {
                'name': 'Burgers',
                'image': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400&h=300&fit=crop'
            },
            {
                'name': 'Pasta',
                'image': 'https://images.unsplash.com/photo-1621996346565-e3dbc353d2e5?w=400&h=300&fit=crop'
            },
            {
                'name': 'Salads',
                'image': 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400&h=300&fit=crop'
            },
            {
                'name': 'Desserts',
                'image': 'https://images.unsplash.com/photo-1565958011703-44f9829ba187?w=400&h=300&fit=crop'
            },
            {
                'name': 'Beverages',
                'image': 'https://images.unsplash.com/photo-1546173159-315724a31696?w=400&h=300&fit=crop'
            }
        ]
        
        categories = {}
        for cat_data in categories_data:
            category = Category(
                name=cat_data['name'],
                image=cat_data['image']
            )
            category.save()
            categories[cat_data['name']] = category
            self.stdout.write(f'Created category: {cat_data["name"]}')
        
        # Create food items
        self.stdout.write('Creating food items...')
        food_items_data = [
            # Pizza Category
            {
                'name': 'Margherita Pizza',
                'description': 'Classic Italian pizza with tomato sauce, mozzarella cheese, and fresh basil',
                'price': 180,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&h=300&fit=crop',
                'category': 'Pizza'
            },
            {
                'name': 'Pepperoni Pizza',
                'description': 'Spicy pepperoni slices with melted cheese and tomato sauce',
                'price': 210,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?w=400&h=300&fit=crop',
                'category': 'Pizza'
            },
            {
                'name': 'BBQ Chicken Pizza',
                'description': 'BBQ sauce base with grilled chicken, red onions, and cilantro',
                'price': 240,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?w=400&h=300&fit=crop',
                'category': 'Pizza'
            },
            
            # Burgers Category
            {
                'name': 'Classic Cheeseburger',
                'description': 'Juicy beef patty with cheese, lettuce, tomato, and special sauce',
                'price': 140,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400&h=300&fit=crop',
                'category': 'Burgers'
            },
            {
                'name': 'Bacon Deluxe Burger',
                'description': 'Premium beef with crispy bacon, cheddar cheese, and caramelized onions',
                'price': 180,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1586190848861-99aa4a171e90?w=400&h=300&fit=crop',
                'category': 'Burgers'
            },
            {
                'name': 'Veggie Burger',
                'description': 'Plant-based patty with fresh vegetables and vegan cheese',
                'price': 150,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1520072959219-c595dc870360?w=400&h=300&fit=crop',
                'category': 'Burgers'
            },
            
            # Pasta Category
            {
                'name': 'Spaghetti Carbonara',
                'description': 'Classic Italian pasta with eggs, cheese, pancetta, and black pepper',
                'price': 200,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1621996346565-e3dbc353d2e5?w=400&h=300&fit=crop',
                'category': 'Pasta'
            },
            {
                'name': 'Fettuccine Alfredo',
                'description': 'Creamy Alfredo sauce with parmesan cheese and butter',
                'price': 210,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1551183053-bf91a1d81141?w=400&h=300&fit=crop',
                'category': 'Pasta'
            },
            
            # Salads Category
            {
                'name': 'Caesar Salad',
                'description': 'Fresh romaine lettuce with Caesar dressing, croutons, and parmesan',
                'price': 125,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400&h=300&fit=crop',
                'category': 'Salads'
            },
            {
                'name': 'Greek Salad',
                'description': 'Mixed greens with feta cheese, olives, tomatoes, and cucumber',
                'price': 140,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1540420773420-3366772f4999?w=400&h=300&fit=crop',
                'category': 'Salads'
            },
            
            # Desserts Category
            {
                'name': 'Chocolate Lava Cake',
                'description': 'Warm chocolate cake with molten center, served with vanilla ice cream',
                'price': 120,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1565958011703-44f9829ba187?w=400&h=300&fit=crop',
                'category': 'Desserts'
            },
            {
                'name': 'Tiramisu',
                'description': 'Classic Italian dessert with coffee-soaked ladyfingers and mascarpone cream',
                'price': 150,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=400&h=300&fit=crop',
                'category': 'Desserts'
            },
            {
                'name': 'New York Cheesecake',
                'description': 'Creamy cheesecake with graham cracker crust and berry compote',
                'price': 130,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1533134242443-d4fd215305ad?w=400&h=300&fit=crop',
                'category': 'Desserts'
            },
            
            # Beverages Category
            {
                'name': 'Fresh Fruit Smoothie',
                'description': 'Blend of seasonal fruits with yogurt and honey',
                'price': 80,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1505252585461-04db1eb84625?w=400&h=300&fit=crop',
                'category': 'Beverages'
            },
            {
                'name': 'Iced Caramel Latte',
                'description': 'Espresso with steamed milk, caramel syrup, and whipped cream',
                'price': 90,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1546173159-315724a31696?w=400&h=300&fit=crop',
                'category': 'Beverages'
            },
            {
                'name': 'Fresh Lemonade',
                'description': 'Homemade lemonade with fresh lemons and mint',
                'price': 60,  # Reduced by 50% and rounded
                'image': 'https://images.unsplash.com/photo-1621263764928-df1444c5e859?w=400&h=300&fit=crop',
                'category': 'Beverages'
            }
        ]
        
        for food_data in food_items_data:
            food_item = FoodItem(
                name=food_data['name'],
                description=food_data['description'],
                price=food_data['price'],
                image=food_data['image'],
                category=categories[food_data['category']],
                available=True
            )
            food_item.save()
            self.stdout.write(f'Created food item: {food_data["name"]}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully populated database with:\n'
                f'- {User.objects.count()} users\n'
                f'- {Category.objects.count()} categories\n'
                f'- {FoodItem.objects.count()} food items'
            )
        )
        
        # Display login credentials
        self.stdout.write('\nLogin Credentials:')
        self.stdout.write('Admin: admin@foodordering.com / admin123')
        self.stdout.write('User: user@foodordering.com / user123') 