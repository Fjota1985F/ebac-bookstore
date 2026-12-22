from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .deployment import deploy, health
from catalog.views import CategoryViewSet, ProductViewSet, OrderViewSet

router = DefaultRouter()
router.register('categories', CategoryViewSet)
router.register('products', ProductViewSet)
router.register('orders', OrderViewSet, basename='order')
urlpatterns = [
    path('healthz/', health, name='health'),
    path('update_server/', deploy, name='deploy'),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
]

from django.conf import settings

if 'debug_toolbar' in settings.INSTALLED_APPS:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()
