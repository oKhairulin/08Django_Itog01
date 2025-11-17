from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.core.cache import cache
from .models import Payment
from collects.models import Collect


@shared_task
def send_payment_success_email(user_email, collect_title, amount, payment_id):
    """Отправка email уведомления об успешном платеже."""
    subject = 'Успешный платеж в сборе ДоброПлюс'
    message = f'''
    Ваш платеж на сумму {amount} руб. в сборе "{collect_title}" успешно обработан.
    
    Благодарим за ваше участие!
    
    С уважением,
    Команда ДоброПлюс
    '''
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user_email],
        fail_silently=False,
    )


@shared_task
def update_collect_stats(collect_id):
    """Обновление статистики сбора."""
    try:
        collect = Collect.objects.get(id=collect_id)
        collect.update_collection_stats()
        
        # Очистка кэшей
        cache.delete('active_collects_list')
        cache.delete(f'collect_{collect_id}_payment_feed')
        
    except Collect.DoesNotExist:
        pass
    