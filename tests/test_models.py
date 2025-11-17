from django.test import TestCase
from django.utils import timezone
from users.models import User
from collects.models import Collect
from payments.models import Payment
from decimal import Decimal

class UserModelTest(TestCase):
    def test_user_creation(self):
        user = User.objects.create_user(
            email='test@example.com',
            password='password123',
            first_name='Test',
            last_name='User',
            phone_number='+79991234567'
        )
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('password123'))

class CollectModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='author@example.com',
            password='password123',
            first_name='Author',
            last_name='Test'
        )
        self.collect = Collect.objects.create(
            author=self.user,
            title='Test Collect',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('10000.00')
        )
    
    def test_collect_creation(self):
        collect = Collect.objects.create(
            author=self.user,
            title='Test Collect',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('10000.00')
        )
        self.assertEqual(collect.title, 'Test Collect')
        self.assertEqual(collect.current_amount, Decimal('0.00'))
    
    def test_collect_progress(self):
        """Тест расчета прогресса сбора."""
        # + платеж для увеличения текущей суммы
        payment = Payment.objects.create(
            user=self.user,
            collect=self.collect,
            amount=Decimal('3000.00')
        )
        
        # Обновляем статистику сбора
        self.collect.update_collection_stats()
        
        # Перезагружаем объект из БД
        self.collect.refresh_from_db()
        
        # Проверяем прогресс
        expected_progress = (Decimal('3000.00') / Decimal('10000.00')) * 100
        self.assertEqual(self.collect.progress_percentage, expected_progress)

class PaymentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@example.com',
            password='password123',
            first_name='Test',
            last_name='User'
        )
        self.collect = Collect.objects.create(
            author=self.user,
            title='Test Collect',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('5000.00')
        )
    
    def test_payment_creation(self):
        payment = Payment.objects.create(
            user=self.user,
            collect=self.collect,
            amount=Decimal('1000.00')
        )
        self.assertEqual(payment.amount, Decimal('1000.00'))
        self.assertTrue(payment.is_successful)
    
    def test_payment_updates_collect_stats(self):
        """Тест что платеж обновляет статистику сбора."""
        initial_amount = self.collect.current_amount
        initial_contributors = self.collect.contributors_count
        
        # Создаем платеж
        payment = Payment.objects.create(
            user=self.user,
            collect=self.collect,
            amount=Decimal('1500.00')
        )
        
        # Перезагружаем сбор из БД
        self.collect.refresh_from_db()
        
        # Проверяем - статистика обновилась
        self.assertEqual(self.collect.current_amount, Decimal('1500.00'))
        self.assertEqual(self.collect.contributors_count, initial_contributors + 1)
