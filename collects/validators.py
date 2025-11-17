from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_future_date(value):
    """Валидатор для проверки, что дата в будущем."""
    if value and value <= timezone.now():
        raise ValidationError('Дата завершения должна быть в будущем.')


def validate_positive_amount(value):
    """Валидатор для проверки положительной суммы."""
    if value <= 0:
        raise ValidationError('Сумма должна быть положительной.')
    