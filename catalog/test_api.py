from rest_framework.test import APITestCase
from .models import Category, Product


class CatalogTests(APITestCase):
    def test_product_detail_and_anonymous_write_denied(self):
        category = Category.objects.create(name='Aventura')
        product = Product.objects.create(title='O mapa', price=9, category=category)
        self.assertEqual(self.client.get(f'/api/products/{product.pk}/').data['title'], 'O mapa')
        self.assertEqual(self.client.post('/api/products/', {}).status_code, 403)
