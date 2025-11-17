import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dboro_plus.settings')

app = Celery('dboro_plus')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
