from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from .models import Category, Order, Product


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


    def test_order_access_with_and_without_token(self):
        owner = get_user_model().objects.create_user(username='leitor')
        other = get_user_model().objects.create_user(username='outro')
        category = Category.objects.create(name='Ficção')
        product = Product.objects.create(title='O dia', price=8, category=category)
        hidden = Order.objects.create(user=other)
        self.assertEqual(self.client.get('/api/orders/').status_code, 401)
        token = Token.objects.create(user=owner)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.client.post('/api/orders/', {'products': [product.pk], 'user': other.pk}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['user'], owner.pk)
        self.assertEqual(self.client.get(f'/api/orders/{hidden.pk}/').status_code, 404)
        self.assertEqual(self.client.get('/api/orders/').data['count'], 1)
