from unittest.mock import patch

from django.test import SimpleTestCase


class DeploymentTests(SimpleTestCase):
    def test_health(self):
        self.assertEqual(self.client.get('/healthz/').json()['service'], 'Bookstore')

    def test_missing_signature_is_rejected(self):
        with patch.dict('os.environ', {'BOOKSTORE_DEPLOY_KEY': 'chave-de-teste', 'API_TOKEN': 'dummy'}):
            response = self.client.post('/update_server/', {}, content_type='application/json')
        self.assertEqual(response.status_code, 403)
