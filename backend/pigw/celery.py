import os

from celery import Celery

from django.conf import settings

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pigw.settings.dev")

app = Celery("pigw")

app.conf.enable_utc = False
app.conf.timezone = settings.TIME_ZONE

app.conf.broker_url = settings.BROKER_URL
app.conf.accept_content = settings.ACCEPT_CONTENT
app.conf.task_serializer = settings.TASK_SERIALIZER
app.conf.broker_connection_retry_on_startup = (
    settings.BROKER_CONNECTION_RETRY_ON_STARTUP
)
app.config_from_object("django.conf:settings", namespace="CELERY")

app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f"Request: {self.request!r}")