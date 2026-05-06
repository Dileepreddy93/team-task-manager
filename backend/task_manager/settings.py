import os
import sys
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlparse

import dj_database_url
from django.core.exceptions import ImproperlyConfigured


def env_list(name: str) -> list[str]:
    value = os.getenv(name, "")
    return [item.strip() for item in value.split(",") if item.strip()]


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() == "true"


def normalize_origin(value: str | None) -> str | None:
    if not value:
        return None

    parsed = urlparse(value.strip())
    if not parsed.scheme or not parsed.netloc:
        raise ImproperlyConfigured(
            f"{value!r} is not a valid absolute URL. Include scheme and host."
        )

    return f"{parsed.scheme}://{parsed.netloc}"


def unique_values(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))


IS_TESTING = "test" in sys.argv
IS_PRODUCTION = not IS_TESTING and not env_bool("DEBUG", False)

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ImproperlyConfigured("SECRET_KEY must be set.")

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env_bool("DEBUG", False)

BACKEND_PUBLIC_URL = normalize_origin(os.getenv("BACKEND_PUBLIC_URL"))
FRONTEND_URL = normalize_origin(os.getenv("FRONTEND_URL"))
RAILWAY_PUBLIC_DOMAIN = os.getenv("RAILWAY_PUBLIC_DOMAIN", "").strip()
if RAILWAY_PUBLIC_DOMAIN:
    BACKEND_PUBLIC_URL = BACKEND_PUBLIC_URL or normalize_origin(
        f"https://{RAILWAY_PUBLIC_DOMAIN}"
    )

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS")
if BACKEND_PUBLIC_URL:
    parsed_backend_url = urlparse(BACKEND_PUBLIC_URL)
    if parsed_backend_url.hostname:
        ALLOWED_HOSTS.append(parsed_backend_url.hostname)
if not ALLOWED_HOSTS:
    if DEBUG or IS_TESTING:
        ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]
    else:
        raise ImproperlyConfigured("ALLOWED_HOSTS must be configured in non-development environments.")
ALLOWED_HOSTS = unique_values(ALLOWED_HOSTS)


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "task_manager.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "task_manager.wsgi.application"


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            ssl_require=not DEBUG,
        )
    }
else:
    if not DEBUG and not IS_TESTING:
        raise ImproperlyConfigured("DATABASE_URL must be set in non-development environments.")

    db_engine = os.getenv("DB_ENGINE", "django.db.backends.sqlite3")
    db_name = os.getenv("DB_NAME", "db.sqlite3")
    if db_engine == "django.db.backends.sqlite3" and not os.path.isabs(db_name):
        db_name = BASE_DIR / db_name

    DATABASES = {
        "default": {
            "ENGINE": db_engine,
            "NAME": db_name,
            "USER": os.getenv("DB_USER", ""),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", ""),
            "PORT": os.getenv("DB_PORT", ""),
        }
    }


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "core.User"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "AUTH_HEADER_TYPES": ("Bearer",),
}

DEFAULT_DEV_ORIGINS = ["http://127.0.0.1:5173", "http://localhost:5173"]

CORS_ALLOW_ALL_ORIGINS = False
cors_allowed_origins = env_list("CORS_ALLOWED_ORIGINS")
if FRONTEND_URL:
    cors_allowed_origins.append(FRONTEND_URL)
if not cors_allowed_origins and (DEBUG or IS_TESTING):
    cors_allowed_origins = DEFAULT_DEV_ORIGINS.copy()
CORS_ALLOWED_ORIGINS = unique_values(cors_allowed_origins)
if not CORS_ALLOWED_ORIGINS and not (DEBUG or IS_TESTING):
    raise ImproperlyConfigured(
        "CORS_ALLOWED_ORIGINS or FRONTEND_URL must be configured in non-development environments."
    )

CORS_ALLOW_CREDENTIALS = True
csrf_trusted_origins = env_list("CSRF_TRUSTED_ORIGINS")
if FRONTEND_URL:
    csrf_trusted_origins.append(FRONTEND_URL)
if BACKEND_PUBLIC_URL:
    csrf_trusted_origins.append(BACKEND_PUBLIC_URL)
if not csrf_trusted_origins and (DEBUG or IS_TESTING):
    csrf_trusted_origins = DEFAULT_DEV_ORIGINS.copy()
CSRF_TRUSTED_ORIGINS = unique_values(csrf_trusted_origins)
if not CSRF_TRUSTED_ORIGINS and not (DEBUG or IS_TESTING):
    raise ImproperlyConfigured(
        "CSRF_TRUSTED_ORIGINS or FRONTEND_URL must be configured in non-development environments."
    )

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", not DEBUG and not IS_TESTING)
SECURE_HSTS_SECONDS = int(
    os.getenv("SECURE_HSTS_SECONDS", "31536000" if not DEBUG and not IS_TESTING else "0")
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS", not DEBUG and not IS_TESTING
)
SECURE_HSTS_PRELOAD = env_bool("SECURE_HSTS_PRELOAD", not DEBUG and not IS_TESTING)
SESSION_COOKIE_SECURE = env_bool("SESSION_COOKIE_SECURE", not DEBUG and not IS_TESTING)
CSRF_COOKIE_SECURE = env_bool("CSRF_COOKIE_SECURE", not DEBUG and not IS_TESTING)

AUTH_REFRESH_COOKIE_NAME = os.getenv("AUTH_REFRESH_COOKIE_NAME", "team_task_refresh")
AUTH_REFRESH_COOKIE_PATH = "/api/"
AUTH_REFRESH_COOKIE_SECURE = os.getenv(
    "AUTH_REFRESH_COOKIE_SECURE",
    "False" if DEBUG else "True",
).lower() == "true"
AUTH_REFRESH_COOKIE_SAMESITE = os.getenv(
    "AUTH_REFRESH_COOKIE_SAMESITE",
    "Lax" if DEBUG else "None",
)
