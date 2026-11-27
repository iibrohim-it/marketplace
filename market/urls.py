from django.urls import path, include
from .views import *
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register('store', StoreViewSet, basename='store')
router.register('categories', CategoryViewSet, basename='categories')
router.register('products', ProductViewSet, basename='products')
router.register('product-images', ProductImageViewSet, basename='product-images')
router.register('cart', CartViewSet, basename='cart')
router.register('cart-items', CartItemViewSet, basename='cart-items')
router.register('orders', OrderViewSet, basename='orders')
router.register('product-reviews', ProductReviewViewSet, basename='product-review')
router.register('store-reviews', StoreReviewViewSet, basename='store-review')
router.register('favorites', FavoriteViewSet, basename='favorites')



urlpatterns = [
    path('', include(router.urls)),
    path('register/', RegisterView.as_view()),
    path('activate/<uidb64>/<token>/', ActivateView.as_view(), name='activate'),
    path('login/', TokenObtainPairView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
    path('logout/', LogoutView.as_view()),
    path('profile/', ProfileView.as_view()),
    path('statistics/', StatisticsView.as_view()),

]
