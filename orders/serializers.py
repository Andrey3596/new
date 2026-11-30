from orders.models import Dish, Category, Order, OrderItem, Profile,DishImage 
from django.contrib.auth.models import User
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'is_superuser']


class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Profile
        fields = ['id', 'user', 'role']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'picture']


class DishImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = DishImage
        fields = ['id', 'dish', 'picture']



class DishSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), write_only=True, source='category'
    )
    
    user = UserSerializer(read_only=True) 

    class Meta:
        model = Dish
        fields = ['id', 'name', 'description', 'price', 'category', 'category_id', 'picture', 'user']

    def create(self, validated_data):
        
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class OrderItemSerializer(serializers.ModelSerializer):
    dish = DishSerializer(read_only=True)
    dish_id = serializers.PrimaryKeyRelatedField(
        queryset=Dish.objects.all(),
        write_only=True,
        source='dish'
    )

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'dish', 'dish_id', 'quantity', 'price']


class OrderSerializer(serializers.ModelSerializer):
    # Используем ProfileSerializer, так как заказ привязан к профилю
    user = ProfileSerializer(read_only=True) 
    
    # В queryset указываем Profile, а не User
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=Profile.objects.all(), 
        write_only=True,
        source='user'
    )
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'user', 'user_id', 'created_at', 'status', 'total_amount', 'items']