# ДоброПлюс - Система групповых денежных сборов

Веб-сервис для организации групповых денежных сборов с современным REST API.

## Возможности

- ✅ Регистрация и аутентификация пользователей
- ✅ Создание денежных сборов с различными поводами
- ✅ Участие в сборах через платежи
- ✅ Отслеживание прогресса сборов
- ✅ Email уведомления
- ✅ Кэширование для повышения производительности
- ✅ Документация API через Swagger
- ✅ Docker контейнеризация

## Технологии

- Python 3.11
- Django
- Django REST Framework
- PostgreSQL
- Redis
- Celery
- Docker & Docker Compose

## Быстрый старт

### 1. Клонирование репозитория и запуск
```bash
git clone <repository-url>
cd dobroplus
python -m venv venv
venv\Scripts\Activate.ps1
python manage.py makemigrations
python manage.py migrate
python manage.py runserver

Автоматическое открытие браузера

## Тесты

python manage.py test tests

Всего тестов: 8

🧪 test_models.py - итого 5 тестов
UserModelTest - 1 тест
    test_user_creation - Проверяет создание пользователя с email и паролем

CollectModelTest - 2 теста
    test_collect_creation - Проверяет создание денежного сбора
    test_collect_progress - Проверяет расчет прогресса сбора после платежа

PaymentModelTest - 2 теста
    test_payment_creation - Проверяет создание платежа
    test_payment_updates_collect_stats - Проверяет обновление статистики сбора после платежа

🧪 test_views.py - итого 3 теста
AuthTests - 2 теста
    test_user_registration - Проверяет API регистрации пользователя
    test_user_login - Проверяет API входа пользователя

CORSTests - 1 тест
    test_cors_headers_present - Проверяет наличие CORS заголовков

Ссылки:
🌐 Адреса страниц приложения ДоброПлюс
🔐 Аутентификация
    http://127.0.0.1:8000/ - Главная страница (авторизация)
    http://127.0.0.1:8000/login/ - Страница входа
    http://127.0.0.1:8000/register/ - Страница регистрации
    http://127.0.0.1:8000/logout/ - Выход из системы

👤 Личный кабинет
    http://127.0.0.1:8000/dashboard/ - Личный кабинет пользователя
    http://127.0.0.1:8000/profile/ - Профиль пользователя (API)

💰 Сборы (Collects)
    http://127.0.0.1:8000/collects/ - Список всех сборов
    http://127.0.0.1:8000/collects/create/ - Создание нового сбора
    http://127.0.0.1:8000/collects/<int:collect_id>/ - Детальная страница сбора

💳 Платежи (Payments)
    http://127.0.0.1:8000/payments/create/ - Создание платежа (HTML форма)
    http://127.0.0.1:8000/payments/<int:collect_id>/ - Страница оплаты для конкретного сбора

Документация API
    http://127.0.0.1:8000/swagger/ - Swagger документация
    http://127.0.0.1:8000/redoc/ - ReDoc документация

⚙️ Админка Django
    http://127.0.0.1:8000/admin/ - Панель администратора
