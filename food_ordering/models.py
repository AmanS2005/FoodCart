from mongoengine import Document, StringField, EmailField, BooleanField, DateTimeField, IntField, DecimalField, ReferenceField, ListField, EmbeddedDocument, EmbeddedDocumentField
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
from datetime import datetime

class User(Document):
    username = StringField(required=True, unique=True, max_length=150)
    email = EmailField(required=True, unique=True)
    password = StringField(required=True)  # Added password field
    first_name = StringField(max_length=30)
    last_name = StringField(max_length=30)
    phone = StringField(max_length=15)
    address = StringField()
    is_admin = BooleanField(default=False)
    is_active = BooleanField(default=True)
    date_joined = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'users',
        'indexes': ['email', 'username']
    }
    
    def __str__(self):
        return self.email

class Category(Document):
    name = StringField(required=True, max_length=100)
    image = StringField()
    created_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'categories',
        'indexes': ['name']
    }
    
    def __str__(self):
        return self.name

class FoodItem(Document):
    name = StringField(required=True, max_length=200)
    description = StringField(required=True)
    price = DecimalField(required=True, precision=2)
    image = StringField()
    category = ReferenceField(Category, required=True)
    available = BooleanField(default=True)
    created_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'food_items',
        'indexes': ['name', 'category', 'available']
    }
    
    def __str__(self):
        return self.name

class OrderItem(EmbeddedDocument):
    food_item = ReferenceField(FoodItem, required=True)
    quantity = IntField(required=True, min_value=1)
    price = DecimalField(required=True, precision=2)
    
    def __str__(self):
        return f"{self.food_item.name} x {self.quantity}"

class Order(Document):
    STATUS_CHOICES = [
        ('not_confirmed', 'Not Confirmed'),
        ('confirmed', 'Confirmed'),
        ('being_prepared', 'Being Prepared'),
        ('food_pickup', 'Food Pickup'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    order_number = StringField(required=True, unique=True, max_length=20)
    user = ReferenceField(User, required=True)
    items = ListField(EmbeddedDocumentField(OrderItem), required=True)
    total_amount = DecimalField(required=True, precision=2)
    status = StringField(choices=STATUS_CHOICES, default='not_confirmed', max_length=20)
    delivery_address = StringField(required=True)
    phone = StringField(required=True, max_length=15)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'orders',
        'indexes': ['order_number', 'user', 'status', 'created_at']
    }
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Order {self.order_number}"

class Review(Document):
    user = ReferenceField(User, required=True)
    food_item = ReferenceField(FoodItem, required=True)
    order = ReferenceField(Order, required=True)
    rating = IntField(required=True, min_value=1, max_value=5)
    comment = StringField()
    created_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'reviews',
        'indexes': ['user', 'food_item', 'order'],
        'unique_together': [('user', 'order', 'food_item')]
    }
    
    def __str__(self):
        return f"Review by {self.user.email} for {self.food_item.name}"

class Cart(Document):
    user = ReferenceField(User, required=True)
    food_item = ReferenceField(FoodItem, required=True)
    quantity = IntField(default=1, min_value=1)
    created_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'cart',
        'indexes': ['user', 'food_item'],
        'unique_together': [('user', 'food_item')]
    }
    
    def __str__(self):
        return f"{self.user.email} - {self.food_item.name} x {self.quantity}"

class Wishlist(Document):
    user = ReferenceField(User, required=True)
    food_item = ReferenceField(FoodItem, required=True)
    created_at = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'wishlist',
        'indexes': ['user', 'food_item'],
        'unique_together': [('user', 'food_item')]
    }
    
    def __str__(self):
        return f"{self.user.email} - {self.food_item.name}"
