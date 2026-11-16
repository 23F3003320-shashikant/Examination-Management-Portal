import os, sys
from celery import Celery, Task
from celery.schedules import crontab

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BROKER_URL =os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/1')
RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/2')
celery_app = Celery('tasks', broker=BROKER_URL, backend=RESULT_BACKEND, include=['tasks'])

class FlaskTask(Task):
    def __call__(self, *args, **kwargs):
        from app import app
        with app.app_context():
            return self.run(*args, **kwargs)


celery_app.Task = FlaskTask
celery_app.conf.timezone = 'Asia/Kolkata'
celery_app.conf.broker_connection_retry_on_startup = True

TEST_MODE = False

celery_app.conf.beat_schedule = {
    'daily-exam-reminder': {
        'task': 'tasks.send_daily_reminder',
        'schedule': crontab() if TEST_MODE else crontab(hour=8, minute=0),
    },
    'monthly-exam-report': {
        'task': 'tasks.send_monthly_report',
        'schedule': crontab() if TEST_MODE else crontab(hour=1, minute=0, day_of_month=1),
    },
}
