from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def send_collect_created_email(user_email, collect_title, collect_id):
    """Отправка email уведомления о создании сбора."""
    subject = 'Сбор успешно создан в ДоброПлюс'
    message = f'''
    Поздравляем! Ваш сбор "{collect_title}" успешно создан и опубликован.
    
    Теперь другие пользователи могут участвовать в вашем сборе.
    
    Ссылка на сбор: http://localhost:8000/api/collects/{collect_id}/
    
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
    