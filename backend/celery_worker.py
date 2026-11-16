import os, sys
from celery import Celery, Task
from celery.schedules import crontab

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BROKER_URL =os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/1')
RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/2')
Celery_app = Celery('tasks', broker=BROKER_URL, backend=RESULT_BACKEND, include=['tasks'])

class FlaskTask(Task):
    def __call__(self, *args, **kwargs):
        from app import app
        with app.app_context():
            return self.run(*args, **kwargs)


Celery_app.Task = FlaskTask
Celery_app.conf.timezone = 'Asia/Kolkata'
Celery_app.conf.broker_connection_retry_on_startup = True

Celery_app.conf.broker_transport_options= {
    'max_retries': 1, 'interval_start': 0, 'interval_step': 0.2, 'interval_max': 0.5,
    'socket_connect_timeout': 1
}

Celery_app.conf.beat_schedule = {
    'daily-exam-remider': {
        'task': 'task.send_daily_reminder',
        'schedule': crontab( minute=4 )
    },
    'monthly-exam-report': {
        'task': 'task.send_monthly_report',
        'schedule': crontab(hour=1, minute=0, day_of_month=1),
    },
}