from datetime import timedelta

from .base import *  # noqa: F403
from .base import SIMPLE_JWT
from decouple import config

DEBUG = True

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME", default="pigw"),
        "USER": config("DB_USER", default="postgres"),
        "PASSWORD": config("DB_PASSWORD", default="postgres"),
        "HOST": config("DB_HOST", default="db"),
        "PORT": config("DB_PORT", default="5432"),
    }
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

SIMPLE_JWT = {
    **SIMPLE_JWT,
    "ACCESS_TOKEN_LIFETIME": timedelta(days=36500),
}


DEV_CSP_CDN_SOURCES = tuple(
    config("CSP_CDN_SOURCES", default="https://cdn.jsdelivr.net", cast=split_csv)  # noqa: F405
)
CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        **CONTENT_SECURITY_POLICY["DIRECTIVES"],  # noqa: F405
        "default-src": ("'self'", "'unsafe-inline'", "data:", *DEV_CSP_CDN_SOURCES),
        "script-src": ("'self'", "'unsafe-inline'", *DEV_CSP_CDN_SOURCES),
        "style-src": ("'self'", "'unsafe-inline'", *DEV_CSP_CDN_SOURCES),
        "img-src": ("'self'", "data:", *DEV_CSP_CDN_SOURCES),
        "font-src": ("'self'", "data:", *DEV_CSP_CDN_SOURCES),
        "connect-src": ("'self'", *DEV_CSP_CDN_SOURCES),
    }
}

ALLOWED_HOSTS = ["*"]