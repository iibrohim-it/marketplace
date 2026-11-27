from .models import *
from .serializers import *
from .permissions import *
from .swagger import image_upload_schema
from rest_framework.generics import CreateAPIView
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str, force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.urls import reverse
from .tasks import send_activation_email
from django.db import transaction
from rest_framework.exceptions import NotFound
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError, PermissionDenied
from django.db.models import Count, Avg, Q


class RegisterView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        url = self.request.build_absolute_uri(
            reverse('activate', kwargs={
                'uidb64': uid,
                'token': token
            })
        )
        transaction.on_commit(
            lambda: send_activation_email.delay(user.email, url)
        )


class ActivateView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, uidb64, token):
        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = CustomUser.objects.get(pk=user_id)

        except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
            return Response(
                {'error': 'Invalid activation link'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if user.is_active:
            return Response(
                {'message': 'Account already activated'}
            )

        if not default_token_generator.check_token(user, token):
            return Response(
                {'error': 'Invalid or expired token'},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.is_active = True
        user.save(update_fields=['is_active'])

        return Response(
            {'message': 'Account activated successfully!'}
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        refresh = request.data.get("refresh")

        if not refresh:
            return Response({"detail": "refresh is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            RefreshToken(refresh).blacklist()
        except TokenError:
            return Response({"detail": "Invalid or expired token!"}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_205_RESET_CONTENT)


class ProfileView(generics.GenericAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_object(self):
        try:
            return Profile.objects.get(user=self.request.user)
        except Profile.DoesNotExist:
            raise NotFound('Profile not found')

    def get(self, request):
        serializer = self.get_serializer(self.get_object())
        return Response(serializer.data)

    @image_upload_schema('avatar')
    def patch(self, request):
        profile = self.get_object()
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @image_upload_schema('avatar')
    def put(self, request):
        profile = self.get_object()
        serializer = self.get_serializer(profile, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request):
        self.get_object().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class StoreViewSet(ModelViewSet):
    queryset = Store.objects.select_related('user').prefetch_related('reviews__user')
    serializer_class = StoreSerializer
    permission_classes = [IsOwner]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @image_upload_schema('logo')
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @image_upload_schema('logo')
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @image_upload_schema('logo')
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.select_related('user')
    serializer_class = CategorySerializer
    permission_classes = [IsOwner]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


def add_product_images(product, images):
    if product.images.count() + len(images) > 10:
        raise ValidationError({'images': 'Maximum 10 images are allowed per product!'})

    for image in images:
        ProductImage.objects.create(product=product, image=image)


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.select_related(
        'category', 'store', 'store__user').prefetch_related('images', 'reviews__user')

    serializer_class = ProductSerializer
    permission_classes = [IsProductOwner]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @image_upload_schema('images', multiple=True)
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        images = request.FILES.getlist('images')

        store = get_object_or_404(
            Store,
            id=request.data.get('store_id'),
            user=request.user
        )

        product = serializer.save(store=store)

        add_product_images(product, images)

        return Response(self.get_serializer(product).data, status=status.HTTP_201_CREATED)


class ProductImageViewSet(ModelViewSet):
    queryset = ProductImage.objects.select_related(
        'product', 'product__store', 'product__store__user'
    )

    serializer_class = ProductImageSerializer
    permission_classes = [IsProductImageOwner]
    parser_classes = [MultiPartParser, FormParser]

    @image_upload_schema('image', multiple=False)
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        product = serializer.validated_data['product']

        if product.store.user != self.request.user:
            raise PermissionDenied('You are not the owner!')

        if product.images.count() >= 10:
            raise ValidationError({
                'images': 'Maximum 10 images are allowed!'
            })

        serializer.save()

    def perform_destroy(self, instance):
        instance.image.delete(save=False)
        instance.delete()


class CartViewSet(ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get']

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user
        ).prefetch_related('items__product')


class CartItemViewSet(ModelViewSet):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'delete']

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user
        ).select_related('cart', 'product', 'product__category', 'product__store'
        ).prefetch_related('product__images')

    def perform_create(self, serializer):
        cart, created = Cart.objects.get_or_create(
            user=self.request.user)

        product = serializer.validated_data['product']

        if CartItem.objects.filter(cart=cart, product=product).exists():
            raise ValidationError('This product is already in your cart!')
        
        serializer.save(cart=cart)


class OrderViewSet(ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        user = self.request.user

        if user.is_staff:
            return Order.objects.all().prefetch_related('items__product')

        return Order.objects.filter(user=user).prefetch_related('items__product')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        order = self.get_object()
        user = request.user

        is_store_owner = order.items.filter(product__store__user=user).exists()

        if not (user.is_staff or is_store_owner):
            raise PermissionDenied(
                'You cannot update this order!'
            )

        return super().partial_update(request, *args, **kwargs)

    def perform_destroy(self, instance):
        if instance.status != 'pending':
            raise ValidationError(
                'You can only cancel pending orders!'
            )

        instance.status = 'cancelled'
        instance.save(update_fields=['status'])


class ProductReviewViewSet(ModelViewSet):
    queryset = ProductReview.objects.select_related('user', 'product')
    serializer_class = ProductReviewSerializer
    permission_classes = [IsOwner]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class StoreReviewViewSet(ModelViewSet):
    queryset = StoreReview.objects.select_related('user', 'store')
    serializer_class = StoreReviewSerializer
    permission_classes = [IsOwner]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FavoriteViewSet(ModelViewSet):
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'delete']

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user
        ).select_related('product')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class StatisticsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        orders = Order.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='pending')),
            completed=Count('id', filter=Q(status='completed')),
            cancelled=Count('id', filter=Q(status='cancelled')),
        )

        best_products = Product.objects.annotate(
            average_rating=Avg('reviews__rating'),
            total_reviews=Count('reviews')).filter(
            total_reviews__gt=0).order_by('-average_rating')[:5]

        best_stores = Store.objects.annotate(
            average_rating=Avg('reviews__rating'),
            total_reviews=Count('reviews')).filter(
            total_reviews__gt=0).order_by('-average_rating')[:5]

        data = {
            'users': CustomUser.objects.count(),
            'stores': Store.objects.count(),
            'products': Product.objects.count(),

            'orders': orders,

            'reviews': {
                'product_reviews': ProductReview.objects.count(),
                'store_reviews': StoreReview.objects.count(),
            },

            'average_rating': {
                'products': ProductReview.objects.aggregate(
                    avg=Avg('rating'))['avg'] or 0,

                'stores': StoreReview.objects.aggregate(
                    avg=Avg('rating'))['avg'] or 0,
            },

            'top_products': [
                {
                    'id': product.id,
                    'name': product.name,
                    'rating': round(product.average_rating, 2),
                    'reviews': product.total_reviews,
                }
                for product in best_products
            ],

            'top_stores': [
                {
                    'id': store.id,
                    'name': store.name,
                    'rating': round(store.average_rating, 2),
                    'reviews': store.total_reviews,
                }
                for store in best_stores
            ],
        }

        return Response(data)