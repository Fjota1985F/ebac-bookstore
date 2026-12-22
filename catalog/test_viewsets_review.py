from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from .models import Category, Order, Product


class ViewSetTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model()
        cls.staff = users.objects.create_user(username='avaliacao', is_staff=True)
        cls.other = users.objects.create_user(username='outra_conta', is_staff=True)
        cls.reader = users.objects.create_user(username='leitor')
        cls.category = Category.objects.create(name='Aventura')
        cls.product = Product.objects.create(title='O mapa', price=9, category=cls.category)
        cls.order = Order.objects.create(user=cls.staff)
        cls.order.products.add(cls.product)
        cls.foreign_order = Order.objects.create(user=cls.other)

    def test_public_categories(self):
        path = '/api/categories/'
        self.assertEqual(self.client.get(path).data['results'][0]['name'], 'Aventura')
        self.assertEqual(self.client.get(f'{path}{self.category.pk}/').status_code, 200)
        self.assertEqual(self.client.post(path, {'name': 'Ciência'}).status_code, 403)

    def test_admin_category_crud(self):
        self.client.force_authenticate(self.staff)
        path = '/api/categories/'
        created = self.client.post(path, {'name': 'Ciência'})
        self.assertEqual(created.status_code, 201)
        detail = f"{path}{created.data['id']}/"
        self.assertEqual(self.client.patch(detail, {'name': 'História'}).data['name'], 'História')
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_product_list_detail_and_reader_permission(self):
        path = '/api/products/'
        self.assertEqual(self.client.get(path).data['results'][0]['title'], 'O mapa')
        detail = f'{path}{self.product.pk}/'
        self.assertEqual(self.client.get(detail).data['category']['name'], 'Aventura')
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.patch(detail, {'title': 'Alterado'}).status_code, 403)

    def test_admin_product_validation_and_crud(self):
        self.client.force_authenticate(self.staff)
        path = '/api/products/'
        data = {'title':'O farol', 'price':'-1.00', 'category_id':self.category.pk}
        rejected = self.client.post(path, data, format='json')
        self.assertEqual(rejected.status_code, 400)
        self.assertIn('price', rejected.data)
        data['price'] = '24.00'
        created = self.client.post(path, data, format='json')
        self.assertEqual(created.status_code, 201)
        detail = f"{path}{created.data['id']}/"
        self.assertEqual(self.client.patch(detail, {'price':'20.00'}).data['price'], '20.00')
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_orders_require_valid_token(self):
        self.assertEqual(self.client.get('/api/orders/').status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION='Token invalido')
        self.assertEqual(self.client.get('/api/orders/').status_code, 401)

    def test_order_crud_is_scoped_to_owner(self):
        from rest_framework.authtoken.models import Token

        token = Token.objects.create(user=self.staff)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        path = '/api/orders/'
        self.assertEqual([o['id'] for o in self.client.get(path).data['results']], [self.order.pk])
        self.assertEqual(self.client.get(f'{path}{self.foreign_order.pk}/').status_code, 404)
        invalid = self.client.post(path, {'products': []}, format='json')
        self.assertEqual(invalid.status_code, 400)
        created = self.client.post(path, {
            'products':[self.product.pk], 'user':self.other.pk,
        }, format='json')
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data['user'], self.staff.pk)
        detail = f"{path}{created.data['id']}/"
        self.assertEqual(self.client.get(detail).data['products'], [self.product.pk])
        self.assertEqual(self.client.patch(detail, {'products': []}, format='json').status_code, 400)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

