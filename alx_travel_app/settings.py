import importlib
import os
from pathlib import Path

# Base directory for this settings file
BASE_DIR = Path(__file__).resolve().parent

# Environment variables
_environ = None
try:
    _environ = importlib.import_module("environ")
except ImportError:
    _environ = None
ENV_FILE = BASE_DIR / ".env"
if _environ and ENV_FILE.exists():
    _environ.Env.read_env(str(ENV_FILE))

# Helpers

def _env_str(key: str, default: str | None = None) -> str | None:
    val = os.getenv(key)
    return val if val is not None else default


def _env_bool(key: str, default: bool = False) -> bool:
    val = os.getenv(key)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


def _env_list(key: str, default: list[str] | None = None) -> list[str]:
    val = os.getenv(key)
    if val is None:
        return default or []
    return [item.strip() for item in val.split(",") if item.strip()]

# Core
SECRET_KEY = _env_str("SECRET_KEY", "change-me")
DEBUG = _env_bool("DEBUG", False)
ALLOWED_HOSTS = _env_list("ALLOWED_HOSTS", ["*"])
CSRF_TRUSTED_ORIGINS = _env_list("CSRF_TRUSTED_ORIGINS", [])

# Installed apps (DRF + CORS)
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
    "drf_yasg",
    "alx_travel_app.listings",
]

# Middleware (CORS should be placed high)
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# URL configuration module
ROOT_URLCONF = "alx_travel_app.urls"

# Django REST framework
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
}

# CORS
CORS_ALLOWED_ORIGINS = _env_list("CORS_ALLOWED_ORIGINS", [])
CORS_ALLOW_ALL_ORIGINS = _env_bool("CORS_ALLOW_ALL_ORIGINS", default=(not bool(CORS_ALLOWED_ORIGINS)))
CORS_ALLOW_CREDENTIALS = _env_bool("CORS_ALLOW_CREDENTIALS", default=True)

# MySQL (via PyMySQL)
try:
    _pymysql = importlib.import_module("pymysql")
    _pymysql.install_as_MySQLdb()
except ImportError:
    # If PyMySQL isn't available now, Django may still work if mysqlclient is installed
    pass
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": _env_str("MYSQL_DATABASE", "alx_travel_app"),
        "USER": _env_str("MYSQL_USER", "root"),
        "PASSWORD": _env_str("MYSQL_PASSWORD", ""),
        "HOST": _env_str("MYSQL_HOST", "127.0.0.1"),
        "PORT": _env_str("MYSQL_PORT", "3306"),
        "OPTIONS": {
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = _env_str("TIME_ZONE", "UTC") or "UTC"
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = "static/"

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
