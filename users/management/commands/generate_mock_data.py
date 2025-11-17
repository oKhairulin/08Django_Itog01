import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker
from users.models import User
from collects.models import Collect
from payments.models import Payment

fake = Faker('ru_RU')


class Command(BaseCommand):
    """
    Management команда для генерации моковых данных.
    Заполняет базу данных тестовыми пользователями, сборами и платежами.
    """
    help = 'Генерация тестовых данных для ДоброПлюс'

    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=50,
            help='Количество пользователей для создания (по умолчанию: 50)'
        )
        parser.add_argument(
            '--collects',
            type=int,
            default=30,
            help='Количество сборов для создания (по умолчанию: 30)'
        )
        parser.add_argument(
            '--payments',
            type=int,
            default=200,
            help='Количество платежей для создания (по умолчанию: 200)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Очистить существующие данные перед созданием новых'
        )

    def handle(self, *args, **options):
        users_count = options['users']
        collects_count = options['collects']
        payments_count = options['payments']
        clear_existing = options['clear']

        self.stdout.write('🎯 Начало генерации тестовых данных для ДоброПлюс...')
        
        if clear_existing:
            self.stdout.write('🗑️ Очистка существующих данных...')
            Payment.objects.all().delete()
            Collect.objects.all().delete()
            User.objects.exclude(is_superuser=True).delete()
            self.stdout.write(self.style.SUCCESS('✅ Существующие данные очищены'))

        # 1. Создание пользователей
        self.stdout.write(f'👥 Создание {users_count} пользователей...')
        users = self.create_users(users_count)
        
        # 2. Создание сборов
        self.stdout.write(f'🎁 Создание {collects_count} сборов...')
        collects = self.create_collects(collects_count, users)
        
        # 3. Создание платежей
        self.stdout.write(f'💰 Создание {payments_count} платежей...')
        self.create_payments(payments_count, users, collects)
        
        # 4. Обновление статистики сборов
        self.stdout.write('📊 Обновление статистики сборов...')
        self.update_collects_stats(collects)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 Генерация данных завершена!\n'
                f'• Пользователей: {User.objects.count()}\n'
                f'• Сборов: {Collect.objects.count()}\n'
                f'• Платежей: {Payment.objects.count()}'
            )
        )

    def create_users(self, count):
        """Создание тестовых пользователей"""
        users = []
        for i in range(count):
            try:
                user = User(
                    email=fake.unique.email(),
                    first_name=fake.first_name(),
                    last_name=fake.last_name(),
                    patronymic=fake.middle_name() if random.random() > 0.3 else '',
                    phone_number=fake.phone_number(),
                    is_active=True
                )
                user.set_password('password123')  # У всех один пароль для тестирования
                users.append(user)
                
                if (i + 1) % 10 == 0:
                    self.stdout.write(f'   Создано {i + 1}/{count} пользователей')
                    
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'   Ошибка создания пользователя: {e}'))
        
        # Пакетное сохранение для скорости
        User.objects.bulk_create(users, batch_size=50)
        self.stdout.write(self.style.SUCCESS(f'✅ Создано {len(users)} пользователей'))
        return list(User.objects.all())

    def create_collects(self, count, users):
        """Создание тестовых сборов"""
        occasions = [choice[0] for choice in Collect.OCCASION_CHOICES]
        collects = []
        
        for i in range(count):
            try:
                author = random.choice(users)
                has_target = random.random() > 0.3  # 70% сборов с целевой суммой
                has_end_date = random.random() > 0.4  # 60% сборов с датой окончания
                
                collect = Collect(
                    author=author,
                    title=self.generate_collect_title(occasions),
                    occasion=random.choice(occasions),
                    description=fake.text(max_nb_chars=300),
                    target_amount=round(random.uniform(5000, 50000), 2) if has_target else None,
                    cover_image=None,  # Можно добавить тестовые изображения
                    end_date=timezone.now() + timezone.timedelta(
                        days=random.randint(1, 365)
                    ) if has_end_date else None,
                    is_active=random.random() > 0.1  # 90% активных сборов
                )
                collects.append(collect)
                
                if (i + 1) % 10 == 0:
                    self.stdout.write(f'   Создано {i + 1}/{count} сборов')
                    
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'   Ошибка создания сбора: {e}'))
        
        Collect.objects.bulk_create(collects, batch_size=30)
        self.stdout.write(self.style.SUCCESS(f'✅ Создано {len(collects)} сборов'))
        return list(Collect.objects.all())

    def create_payments(self, count, users, collects):
        """Создание тестовых платежей"""
        payments = []
        active_collects = [c for c in collects if c.is_active and not c.is_completed]
        
        if not active_collects:
            self.stdout.write(self.style.WARNING('⚠️ Нет активных сборов для создания платежей'))
            return
        
        for i in range(count):
            try:
                user = random.choice(users)
                collect = random.choice(active_collects)
                
                # Проверяем, не превысит ли платеж целевую сумму
                max_amount = None
                if collect.target_amount:
                    remaining = collect.target_amount - collect.current_amount
                    max_amount = max(100, float(remaining))  # Минимум 100 рублей
                
                amount = round(random.uniform(100, 5000 if not max_amount else min(5000, max_amount)), 2)
                
                payment = Payment(
                    user=user,
                    collect=collect,
                    amount=amount,
                    is_successful=random.random() > 0.05,  # 95% успешных платежей
                    comment=fake.sentence() if random.random() > 0.7 else ''
                )
                payments.append(payment)
                
                if (i + 1) % 50 == 0:
                    self.stdout.write(f'   Создано {i + 1}/{count} платежей')
                    
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'   Ошибка создания платежа: {e}'))
        
        Payment.objects.bulk_create(payments, batch_size=100)
        self.stdout.write(self.style.SUCCESS(f'✅ Создано {len(payments)} платежей'))

    def update_collects_stats(self, collects):
        """Обновление статистики для всех сборов"""
        for collect in collects:
            try:
                collect.update_collection_stats()
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'   Ошибка обновления сбора {collect.id}: {e}'))
        
        self.stdout.write(self.style.SUCCESS('✅ Статистика сборов обновлена'))

    def generate_collect_title(self, occasions):
        """Генерация реалистичных названий сборов"""
        occasion_titles = {
            'birthday': [
                "Сбор на день рождения",
                "Подарок на юбилей", 
                "Сюрприз для именинника",
                "Праздничный сбор"
            ],
            'wedding': [
                "Сбор на свадьбу",
                "Подарок молодоженам",
                "Свадебный сюрприз",
                "На медовый месяц"
            ],
            'housing': [
                "Помощь с ЖКХ",
                "Сбор на ремонт",
                "На коммунальные услуги",
                "Помощь с ипотекой"
            ],
            'school': [
                "Сбор на школьные нужды",
                "На учебники и пособия",
                "Школьный проект",
                "Образовательный сбор"
            ],
            'project': [
                "Поддержка проекта",
                "Стартап сбор",
                "Развитие бизнеса",
                "Творческий проект"
            ],
            'holiday': [
                "Праздничный сбор",
                "Подготовка к празднику",
                "Сбор на корпоратив",
                "Новогодний сюрприз"
            ],
            'other': [
                "Помощь в трудной ситуации",
                "Благотворительный сбор",
                "Сбор на лечение",
                "Поддержка семьи"
            ]
        }
        
        occasion = random.choice(occasions)
        base_titles = occasion_titles.get(occasion, ["Сбор средств"])
        title = random.choice(base_titles)
        
        # Добавляем разнообразия
        if random.random() > 0.5:
            additions = ["для семьи", "другу", "коллеге", "близкому человеку", "всем миром"]
            title += f" {random.choice(additions)}"
        
        return title
    