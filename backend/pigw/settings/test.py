from .base import *  # noqa: F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

API_INTAKE_KEY = "test-intake-key"
PHI_ENCRYPTION_KEY = "hI9p10MvpCv8pPZR3DrDKeFgRRo8MEwhcxH--JfFH58="
