from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import Category, Product
from .serializers import CategorySerializer, OrderSerializer, ProductSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Ficção')
        self.user = get_user_model().objects.create_user(username='leitor')

    def test_category_fields_and_validation(self):
        serializer = CategorySerializer(data={'name': 'História'})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        category = serializer.save()
        self.assertEqual(serializer.data, {'id': category.id, 'name': 'História'})
        self.assertFalse(CategorySerializer(data={}).is_valid())
        self.assertFalse(CategorySerializer(data={'name': 'Ficção'}).is_valid())

    def test_product_creation_and_nested_category(self):
        serializer = ProductSerializer(data={
            'title': 'A Ponte', 'price': '29.90', 'category_id': self.category.pk
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.save().category, self.category)
        self.assertEqual(serializer.data['category'], {
            'id': self.category.pk, 'name': 'Ficção',
        })
        self.assertNotIn('category_id', serializer.data)

    def test_product_rejects_negative_price_and_invalid_category(self):
        serializer = ProductSerializer(data={
            'title': 'A Ponte', 'price': '-1.00', 'category_id': 999
        })
        self.assertFalse(serializer.is_valid())
        self.assertEqual(set(serializer.errors), {'price', 'category_id'})

    def test_order_requires_products_and_sets_owner_on_save(self):
        product = Product.objects.create(title='A Ponte', price=29, category=self.category)
        self.assertFalse(OrderSerializer(data={'products': []}).is_valid())
        serializer = OrderSerializer(data={'products': [product.pk]})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        order = serializer.save(user=self.user)
        self.assertEqual(list(order.products.all()), [product])
        self.assertEqual(serializer.data['user'], self.user.pk)
        self.assertIn('created_at', serializer.data)
