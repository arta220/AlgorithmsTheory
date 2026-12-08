
from django.test import TestCase, Client

from .models import Credentials
from .activity import activity_logger


class CredentialsTests(TestCase):

    def setUp(self):
        self.client = Client()

        activity_logger.logs.clear()
        activity_logger.statistics.clear()

    def test_add_record(self):
        response = self.client.post('/add', {
            'website': 'https://example.com',
            'login': 'testuser',
            'password': 'testpassword'
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Credentials.objects.count(), 1)

        self.assertEqual(
            activity_logger.statistics['ADD'],
            1
        )

    def test_update_record(self):
        record = Credentials.objects.create(
            website='https://old.example',
            login='olduser',
            password='oldpassword'
        )

        response = self.client.post('/update', {
            'id': record.id,
            'website': 'https://new.example',
            'login': 'newuser',
            'password': 'newpassword'
        })

        self.assertEqual(response.status_code, 302)

        record.refresh_from_db()

        self.assertEqual(record.website, 'https://new.example')
        self.assertEqual(record.login, 'newuser')

        self.assertEqual(
            activity_logger.statistics['UPDATE'],
            1
        )

    def test_delete_record(self):
        record = Credentials.objects.create(
            website='https://example.com',
            login='testuser',
            password='testpassword'
        )

        record_id = record.id

        response = self.client.post('/delete', {
            'id': record_id
        })

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Credentials.objects.filter(id=record_id).exists()
        )

        self.assertEqual(
            activity_logger.statistics['DELETE'],
            1
        )

    def test_delete_missing_record(self):
        response = self.client.post('/delete', {
            'id': 999999
        })

        self.assertEqual(response.status_code, 404)

        self.assertEqual(len(activity_logger.logs), 0)

    def test_home_page(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('activity_logs', response.context)
        self.assertIn('activity_stats', response.context)
