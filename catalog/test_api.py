from rest_framework.test import APITestCase
from .models import Category, Product


class CatalogTests(APITestCase):
    def test_product_detail_and_anonymous_write_denied(self):
        category = Category.objects.create(name='Aventura')
        product = Product.objects.create(title='O mapa', price=9, category=category)
        self.assertEqual(self.client.get(f'/api/products/{product.pk}/').data['title'], 'O mapa')
        self.assertEqual(self.client.post('/api/products/', {}).status_code, 403)


    def test_product_pages_are_stable(self):
        category = Category.objects.create(name='Aventura')
        for i in range(8):
            Product.objects.create(title=f'Livro {i}', price=9, category=category)
        page = self.client.get('/api/products/').data
        self.assertEqual(page['count'], 8)
        self.assertEqual(len(page['results']), 5)
        self.assertTrue(page['next'].endswith('?page=2'))
        self.assertIsNone(page['previous'])
        self.assertEqual(len(self.client.get('/api/products/?page=2').data['results']), 3)
