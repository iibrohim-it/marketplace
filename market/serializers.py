from rest_framework.serializers import ModelSerializer, PrimaryKeyRelatedField, ValidationError
from rest_framework import serializers
from .models import *


class RegisterSerializer(ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True},
        }

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            **validated_data, 
            is_active=False
        )
        Profile.objects.create(user=user)
        return user


class ProfileSerializer(ModelSerializer):
    username = serializers.CharField(
        source='user.username',
        read_only=True
    )
    class Meta:
        model = Profile
        fields = ['username', 'first_name', 'last_name', 'phone', 'avatar', 'address', 'created_at']
        read_only_fields = ['created_at']


class StoreReviewReadSerializer(ModelSerializer):
    user = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = StoreReview
        fields = ['id', 'user', 'rating', 'description', 'created_at']


class StoreSerializer(ModelSerializer):
    reviews = StoreReviewReadSerializer(
        many=True,
        read_only=True
    )
    username = serializers.CharField(
        source='user.username',
        read_only=True
    )
    class Meta:
        model = Store
        fields = ['id', 'username', 'name', 'description', 'logo', 'phone', 'address',
                 'email', 'reviews', 'created_at']
        read_only_fields = ['id', 'username', 'created_at']


class CategorySerializer(ModelSerializer):
    username = serializers.CharField(
        source='user.username',
        read_only=True
    )
    class Meta:
        model = Category
        fields = ['id', 'name', 'username', 'is_active', 'created_at']
        read_only_fields = ['id', 'username', 'created_at']


class ProductImageSerializer(ModelSerializer):
    product_id = PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = ProductImage
        fields = ['id', 'product_id', 'image']
        read_only_fields = ['id']


class ProductReviewReadSerializer(ModelSerializer):
    user = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = ProductReview
        fields = ['id', 'user', 'rating', 'description', 'created_at']


class ProductSerializer(ModelSerializer):
    reviews = ProductReviewReadSerializer(
        many=True,
        read_only=True
    )
    images = ProductImageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True
    )
    store = StoreSerializer(read_only=True)
    store_id = PrimaryKeyRelatedField(
        queryset=Store.objects.all(),
        source='store',
        write_only=True
    )
    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'quantity', 'category', 'category_id',
            'store', 'store_id', 'images', 'reviews', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CartItemSerializer(ModelSerializer):
    product = ProductSerializer(read_only=True)

    product_id = PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id']


class CartSerializer(ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'items', 'created_at']


class OrderItemSerializer(ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_id', 'price', 'quantity']
        read_only_fields = ['id', 'product', 'price']


class OrderSerializer(ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['id', 'status', 'created_at', 'items']
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        items = validated_data['items']

        if not items:
            raise ValidationError({'items': 'Order must contain products!'})

        order = Order.objects.create(user=validated_data['user'])

        for item in items:
            product = item['product']

            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=item['quantity']
            )

        return order


class ProductReviewSerializer(ModelSerializer):
    product_id = PrimaryKeyRelatedField(
        source='product',
        queryset=Product.objects.all()
    )

    class Meta:
        model = ProductReview
        fields = ['id', 'product_id', 'rating', 'description', 'created_at']
        read_only_fields = ['id', 'created_at']


class StoreReviewSerializer(ModelSerializer):
    store_id = PrimaryKeyRelatedField(
        source='store',
        queryset=Store.objects.all()
    )

    class Meta:
        model = StoreReview
        fields = ['id', 'store_id', 'rating', 'description', 'created_at']
        read_only_fields = ['id', 'created_at']


class FavoriteSerializer(ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = Favorite
        fields = ['id', 'product', 'product_id', 'created_at']
        read_only_fields = ['id', 'product', 'created_at']

    def validate_product_id(self, value):
        user = self.context['request'].user

        if Favorite.objects.filter(user=user, product=value).exists():
            raise ValidationError('This product is already in your favorite!')
        return value    

        