from app import create_app
from extensions import celery
from celery.schedules import crontab

flask_app = create_app()


class FlaskTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)

celery.Task = FlaskTask


celery.conf.update(
    broker_url='redis://localhost:6379/0',
    result_backend='redis://localhost:6379/0',
    timezone='Asia/Kolkata',

    include=[
        'tasks.exports', 
        'tasks.reports', 
        'tasks.reminders', 
        'tasks.emails'
    ]
)

celery.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'tasks.reminders.daily_reminders',
        'schedule': crontab(hour=8, minute=0),  
    },
    'generate-monthly-report': {
        'task': 'tasks.reports.monthly_report',
        'schedule': crontab(day_of_month='1', hour=0, minute=0),  
    }
}