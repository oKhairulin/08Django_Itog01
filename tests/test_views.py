from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User


class AuthTests(TestCase):
    """Тесты аутентификации."""
    
    def setUp(self):
        self.client = APIClient()
        self.user_data = {
            'email': 'test@example.com',
            'password': 'password123',
            'password_confirm': 'password123',
            'first_name': 'Тест',
            'last_name': 'Пользователь',
            'phone_number': '+79991234567'
        }
    
    def test_user_registration(self):
        """Тест регистрации пользователя."""
        url = reverse('register')
        response = self.client.post(url, self.user_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue('user' in response.data)
        self.assertEqual(response.data['user']['email'], self.user_data['email'])
    
    def test_user_login(self):
        """Тест входа пользователя."""
        # Регистрируем пользователя
        User.objects.create_user(
            email=self.user_data['email'],
            password=self.user_data['password'],
            first_name=self.user_data['first_name'],
            last_name=self.user_data['last_name'],
            phone_number=self.user_data['phone_number']
        )
        
        url = reverse('login')
        login_data = {
            'email': self.user_data['email'],
            'password': self.user_data['password']
        }
        
        response = self.client.post(url, login_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue('user' in response.data)

class CORSTests(TestCase):
    def setUp(self):
        self.client = APIClient()
    
    def test_cors_headers_present(self):
        """Проверка что CORS заголовки присутствуют."""
        response = self.client.options('/api/collects/', HTTP_ORIGIN='http://localhost:3000')
        
        # Проверяем наличие CORS заголовков
        self.assertIn('Access-Control-Allow-Origin', response)
        self.assertIn('Access-Control-Allow-Credentials', response)
    
    def test_cors_allowed_origins(self):
        """Проверка разрешенных origins."""
        # Разрешенный origin
        response = self.client.get('/api/collects/', HTTP_ORIGIN='http://localhost:3000')
        self.assertEqual(response['Access-Control-Allow-Origin'], 'http://localhost:3000')
        
        # Другой разрешенный origin
        response = self.client.get('/api/collects/', HTTP_ORIGIN='http://127.0.0.1:3000')
        self.assertEqual(response['Access-Control-Allow-Origin'], 'http://127.0.0.1:3000')
        