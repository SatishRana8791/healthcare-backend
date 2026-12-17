from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AuthenticationAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth-register')
        self.login_url = reverse('auth-login')

    def test_register_success(self):
        payload = {
            'name': 'Alice Doctor',
            'email': 'Alice@Example.com',
            'password': 'StrongPassword123!',
        }
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user']['email'], 'alice@example.com')
        self.assertNotIn('password', response.data['user'])
        self.assertTrue(User.objects.filter(email='alice@example.com').exists())

    def test_register_duplicate_email_fails(self):
        User.objects.create_user(
            email='alice@example.com',
            name='Alice',
            password='StrongPassword123!',
        )
        payload = {
            'name': 'Alice Two',
            'email': 'ALICE@example.com',
            'password': 'StrongPassword123!',
        }
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_weak_password_fails(self):
        payload = {
            'name': 'Alice',
            'email': 'alice@example.com',
            'password': '123',
        }
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_case_insensitive_email_returns_tokens(self):
        User.objects.create_user(
            email='alice@example.com',
            name='Alice',
            password='StrongPassword123!',
        )
        response = self.client.post(
            self.login_url,
            {'email': 'Alice@Example.com', 'password': 'StrongPassword123!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'], 'alice@example.com')

    def test_login_invalid_credentials_returns_401(self):
        User.objects.create_user(
            email='alice@example.com',
            name='Alice',
            password='StrongPassword123!',
        )
        response = self.client.post(
            self.login_url,
            {'email': 'alice@example.com', 'password': 'WrongPassword!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
