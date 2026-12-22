from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser
from rest_framework.viewsets import ModelViewSet
from .models import Category, Order, Product
from .serializers import CategorySerializer, OrderSerializer, ProductSerializer


class CatalogPermissions(IsAuthenticatedOrReadOnly):
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return IsAdminUser().has_permission(request, view)


class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.order_by('pk')
    serializer_class = CategorySerializer
    permission_classes = [CatalogPermissions]


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.select_related('category').order_by('pk')
    serializer_class = ProductSerializer
    permission_classes = [CatalogPermissions]


class OrderViewSet(ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('products').order_by('pk')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
