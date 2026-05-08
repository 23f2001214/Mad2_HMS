from app import create_app
from celery.schedules import crontab
import app.tasks.celery_tasks

# 1. Create the Flask app
flask_app = create_app()

# 2. Extract the celery instance bound to the app context
celery = flask_app.extensions["celery"]

# 3. Schedule the Cron Jobs (Beat Schedule)
celery.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'daily_reminders',
        'schedule': crontab(minute='*'),
    },
    'send-monthly-reports': {
        'task': 'monthly_report',
        'schedule': crontab(minute='*'), 
    }
}