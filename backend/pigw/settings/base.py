import os
import json
from datetime import timedelta
from pathlib import Path
from decouple import config
from celery.schedules import crontab

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = config("SECRET_KEY")

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS", default="*", cast=lambda v: [s.strip() for s in v.split(",")]
)

def split_csv(value):
    return [item.strip() for item in value.split(",") if item.strip()]


def normalize_csp_sources(values):
    csp_keywords = {
        "self",
        "none",
        "unsafe-inline",
        "unsafe-eval",
        "unsafe-hashes",
        "strict-dynamic",
        "report-sample",
        "unsafe-allow-redirects",
        "wasm-unsafe-eval",
    }
    normalized = []
    for source in values:
        token = source.strip()
        keyword = token.strip("'\"").lower()
        if keyword in csp_keywords:
            normalized.append(f"'{keyword}'")
        else:
            normalized.append(token)
    return tuple(normalized)

def get_apps_from_root():
    def valid_app(folder_path):
        return (
            folder_path.is_dir()
            and (folder_path / "__init__.py").exists()
            and not (folder_path / ".disable").exists()
            and folder_path.name != "pigw"
        )

    apps = []
    seen = set()

    # (path_to_check, import_prefix)
    search_paths = [
        (BASE_DIR, ""),  # top-level apps
        (BASE_DIR / "apps", "apps."),  # apps under /apps
    ]

    for root, prefix in search_paths:
        if not root.exists():
            continue
        for folder in os.listdir(root):
            folder_path = root / folder
            if valid_app(folder_path):
                app_name = f"{prefix}{folder}"
                if app_name not in seen:
                    apps.append(app_name)
                    seen.add(app_name)

    return apps


INSTALLED_APPS = [
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "csp",
    "django_celery_beat",
    "drf_spectacular",
    "channels",
    "storages",
    "django_filters",
    *get_apps_from_root(),
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "pigw.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": ["templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

ASGI_APPLICATION = "pigw.asgi.application"

APPEND_SLASH = False


# ------------------------
# Static Files
# ------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"

# ------------------------
# Media Files
# ------------------------
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"



DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_RENDERER_CLASSES": ("rest_framework.renderers.JSONRenderer",),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_VERSIONING_CLASS": "rest_framework.versioning.URLPathVersioning",
    "DEFAULT_VERSION": "v1",
    "ALLOWED_VERSIONS": [
        "v1",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.yf_core.exceptions.custom_exception_handler",
    "NON_FIELD_ERRORS_KEY": "non_field_errors",
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
}

BROKER_URL = config("REDIS_URL", default="redis://redis:6379/0")
ACCEPT_CONTENT = ["application/json"]
TASK_SERIALIZER = "json"
TIMEZONE = "UTC"
BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_RESULT_BACKEND = BROKER_URL



# ============================================================
# REDIS CACHING CONFIGURATION
# ============================================================

REDIS_URL = config("REDIS_URL", default="redis://redis:6379/1")

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": REDIS_URL,
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "SERIALIZER": "django_redis.serializers.json.JSONSerializer",
            "IGNORE_EXCEPTIONS": True,
        },
        "TIMEOUT": 600,
    }
}

CACHE_TTL = 60 * 10


CELERY_BEAT_SCHEDULE = {
    
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Pigw API",
    "VERSION": "1.0.5",
    "SERVE_INCLUDE_SCHEMA": False,
    "AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    # Declared tags get stable descriptions in Swagger; merge with auto-discovered tags.
    "TAGS": [
        
    ],
    "SWAGGER_UI_SETTINGS": {"persistAuthorization": True},
}

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {"hosts": [("redis", 6379)]},
    },
}

EMAIL_BACKEND = "apps.yf_core.email_backends.DynamicEmailBackend"

# ============================================================
# STORAGE CONFIGURATION
# ============================================================
STORAGES = {
    "default": {
        "BACKEND": "apps.yf_core.storage.backends.DynamicS3Storage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

ADMIN_URL = config("ADMIN_URL", default="admin/")

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    default="http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    cast=split_csv,
)
CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default="http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    cast=split_csv,
)
# X-Frame-Options supports only DENY or SAMEORIGIN.
X_FRAME_OPTIONS = config("X_FRAME_OPTIONS", default="SAMEORIGIN").strip().upper()
if X_FRAME_OPTIONS not in {"DENY", "SAMEORIGIN"}:
    X_FRAME_OPTIONS = "SAMEORIGIN"

FRAME_ANCESTORS_SOURCES = normalize_csp_sources(
    config(
        "CSP_FRAME_ANCESTORS",
        default="self,http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
        cast=split_csv,
    )
)
CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        "default-src": ("'self'",),
        "frame-ancestors": FRAME_ANCESTORS_SOURCES,
    }
}
CORS_ALLOW_HEADERS = [
    "accept",
    "authorization",
    "content-type",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
    "referer",
    "origin",
    "x-frame-options",
    "Frontend-Path",
    "Is-Select-Option",
    "branch-id",
    "idempotency-key",
    "If-Match",
]





CELERY_BEAT_MAX_LOOP_INTERVAL = 10  # seconds
CELERY_TASK_DEFAULT_QUEUE = "default"



# ============================================================
# LOGGING CONFIGURATION
# ============================================================
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "level": "INFO",
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": True,
        },
        "apps.yf_document.tasks": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "DEBUG_LOG": {  # Used by apps.yf_hr.tasks.leave_sla
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

TIME_ZONE = config("TIME_ZONE", default="UTC")
LANGUAGE_CODE = config("LANGUAGE_CODE", default="en-us")
USE_I18N = config("USE_I18N", default=True, cast=bool)
USE_TZ = config("USE_TZ", default=True, cast=bool)