import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medizen.settings')
app = Celery('medizen')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'check-reminders-every-minute': {
        'task': 'reminders.scheduler.beat_check_reminders',
        'schedule': crontab(minute='*'),  # every minute
    },
}