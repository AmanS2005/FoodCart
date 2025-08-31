from rest_framework import serializers
from .models import User, Category, FoodItem, Order, OrderItem, Review, Cart, Wishlist

class UserSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    email = serializers.EmailField()
    username = serializers.CharField()
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)
    is_admin = serializers.BooleanField(read_only=True)
    
    def create(self, validated_data):
        user = User(**validated_data)
        user.save()
        return user
    
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class UserRegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.password = password  # In production, hash the password
        user.save()
        return user

class CategorySerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    name = serializers.CharField()
    image = serializers.CharField(required=False, allow_blank=True)
    created_at = serializers.DateTimeField(read_only=True)
    
    def create(self, validated_data):
        category = Category(**validated_data)
        category.save()
        return category
    
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class FoodItemSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    name = serializers.CharField()
    description = serializers.CharField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    image = serializers.CharField(required=False, allow_blank=True)
    category = serializers.CharField()
    category_name = serializers.CharField(read_only=True)
    available = serializers.BooleanField(default=True)
    created_at = serializers.DateTimeField(read_only=True)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['category_name'] = instance.category.name if instance.category else ''
        return data
    
    def create(self, validated_data):
        category_id = validated_data.pop('category')
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise serializers.ValidationError(f"Category with id {category_id} does not exist")
        validated_data['category'] = category
        food_item = FoodItem(**validated_data)
        food_item.save()
        return food_item
    
    def update(self, instance, validated_data):
        if 'category' in validated_data:
            category_id = validated_data.pop('category')
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                raise serializers.ValidationError(f"Category with id {category_id} does not exist")
            validated_data['category'] = category
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class OrderItemSerializer(serializers.Serializer):
    food_item = serializers.CharField()
    food_item_name = serializers.CharField(read_only=True)
    food_item_image = serializers.CharField(read_only=True)
    quantity = serializers.IntegerField(min_value=1)
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['food_item_name'] = instance.food_item.name if instance.food_item else ''
        data['food_item_image'] = instance.food_item.image if instance.food_item else ''
        return data
    
    def create(self, validated_data):
        food_item_id = validated_data.pop('food_item')
        try:
            food_item = FoodItem.objects.get(id=food_item_id)
        except FoodItem.DoesNotExist:
            raise serializers.ValidationError(f"Food item with id {food_item_id} does not exist")
        validated_data['food_item'] = food_item
        return OrderItem(**validated_data)

class OrderSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    order_number = serializers.CharField(read_only=True)
    user = serializers.CharField(read_only=True)
    user_email = serializers.CharField(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    status = serializers.CharField()
    delivery_address = serializers.CharField()
    phone = serializers.CharField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['user'] = str(instance.user.id) if instance.user else ''
        data['user_email'] = instance.user.email if instance.user else ''
        data['items'] = OrderItemSerializer(instance.items, many=True).data if instance.items else []
        return data
    
    def create(self, validated_data):
        order = Order(**validated_data)
        order.save()
        return order
    
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class ReviewSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user = serializers.CharField(read_only=True)
    user_email = serializers.CharField(read_only=True)
    food_item = serializers.CharField()
    food_item_name = serializers.CharField(read_only=True)
    order = serializers.CharField()
    rating = serializers.IntegerField(min_value=1, max_value=5)
    comment = serializers.CharField(required=False, allow_blank=True)
    created_at = serializers.DateTimeField(read_only=True)
    
    def create(self, validated_data):
        food_item_id = validated_data.pop('food_item')
        order_id = validated_data.pop('order')
        try:
            food_item = FoodItem.objects.get(id=food_item_id)
        except FoodItem.DoesNotExist:
            raise serializers.ValidationError(f"Food item with id {food_item_id} does not exist")
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            raise serializers.ValidationError(f"Order with id {order_id} does not exist")
        validated_data['food_item'] = food_item
        validated_data['order'] = order
        review = Review(**validated_data)
        review.save()
        return review
    
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class CartSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user = serializers.CharField(read_only=True)
    food_item = serializers.CharField()
    food_item_name = serializers.CharField(read_only=True)
    food_item_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    food_item_image = serializers.CharField(read_only=True)
    quantity = serializers.IntegerField(min_value=1, default=1)
    total_price = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(read_only=True)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['food_item_name'] = instance.food_item.name if instance.food_item else ''
        data['food_item_price'] = str(instance.food_item.price) if instance.food_item else '0.00'
        data['food_item_image'] = instance.food_item.image if instance.food_item else ''
        return data
    
    def get_total_price(self, obj):
        return obj.food_item.price * obj.quantity
    
    def create(self, validated_data):
        food_item_id = validated_data.pop('food_item')
        try:
            food_item = FoodItem.objects.get(id=food_item_id)
        except FoodItem.DoesNotExist:
            raise serializers.ValidationError(f"Food item with id {food_item_id} does not exist")
        validated_data['food_item'] = food_item
        cart_item = Cart(**validated_data)
        cart_item.save()
        return cart_item
    
    def update(self, instance, validated_data):
        if 'food_item' in validated_data:
            food_item_id = validated_data.pop('food_item')
            try:
                food_item = FoodItem.objects.get(id=food_item_id)
            except FoodItem.DoesNotExist:
                raise serializers.ValidationError(f"Food item with id {food_item_id} does not exist")
            validated_data['food_item'] = food_item
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance 