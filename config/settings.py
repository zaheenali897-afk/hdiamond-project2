"""
Settings for the H Diamond Jewellery project.

Secrets and machine-specific values are read from the .env file
(see .env.example) so nothing sensitive is hard-coded here.
"""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(name, default=False):
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "")
DEBUG = env_bool("DJANGO_DEBUG", False)
if not SECRET_KEY:
    if DEBUG:
        # Only acceptable for local development. Set DJANGO_SECRET_KEY in .env.
        SECRET_KEY = "dev-only-insecure-key-change-me"
    else:
        raise RuntimeError("DJANGO_SECRET_KEY must be set in .env when DEBUG is off.")

ALLOWED_HOSTS = [h.strip() for h in os.getenv("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "django.forms",
    # Project apps
    "apps.products",
    "apps.website",
    "apps.customers",
    "apps.cart",
    "apps.orders",
    "apps.wishlist",
    "apps.appointments",
    "apps.blog",
    "apps.dashboard",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # serves /static/ efficiently in production
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.website.middleware.OriginalImagesMiddleware",  # pictures copied to static/images/ appear automatically
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.website.context_processors.site",
                "apps.dashboard.context_processors.dashboard_counts",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

# SQLite for local development. Switching to PostgreSQL later only needs
# DATABASE_ENGINE=postgresql and the DB_* values in .env (plus `pip install psycopg`).
# Hosting providers often give one DATABASE_URL instead, e.g. postgres://user:password@host:5432/dbname
# (it takes priority over DATABASE_ENGINE / DB_* when set).
_database_url = os.getenv("DATABASE_URL", "").strip()
if _database_url:
    from urllib.parse import unquote, urlparse

    _url = urlparse(_database_url)
    if _url.scheme not in {"postgres", "postgresql", "pgsql"}:
        raise ImproperlyConfigured("DATABASE_URL must start with postgres:// (PostgreSQL is the production database).")
    os.environ["DATABASE_ENGINE"] = "postgresql"
    os.environ["DB_NAME"] = unquote(_url.path.lstrip("/"))
    os.environ["DB_USER"] = unquote(_url.username or "")
    os.environ["DB_PASSWORD"] = unquote(_url.password or "")
    os.environ["DB_HOST"] = _url.hostname or "localhost"
    os.environ["DB_PORT"] = str(_url.port or 5432)
if os.getenv("DATABASE_ENGINE", "sqlite") == "postgresql":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("DB_NAME", ""),
            "USER": os.getenv("DB_USER", ""),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "localhost"),
            "PORT": os.getenv("DB_PORT", "5432"),
            "CONN_MAX_AGE": int(os.getenv("DB_CONN_MAX_AGE", "60")),
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": {"sslmode": os.getenv("DB_SSLMODE")} if os.getenv("DB_SSLMODE") else {},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": os.getenv("SQLITE_PATH") or BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Europe/London"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    # Compressed, cache-busted static files when DEBUG is off (run `collectstatic` on deploy).
    "staticfiles": {"BACKEND": "config.storage.DevVersionedStaticFilesStorage" if DEBUG
                    else "config.storage.ForgivingManifestStaticFilesStorage"},
}

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Folder for your ORIGINAL website image files (same file names as in your original HTML). Pictures copied
# here appear in their original places automatically (see apps/website/image_sync.py). No collectstatic needed.
ORIGINAL_IMAGES_DIR = Path(os.getenv("ORIGINAL_IMAGES_DIR", str(BASE_DIR / "static" / "images")))

# Upload limits (bytes). Product images larger than this are rejected by the form.
MAX_IMAGE_UPLOAD_SIZE = int(os.getenv("MAX_IMAGE_UPLOAD_SIZE", 15 * 1024 * 1024))
if MAX_IMAGE_UPLOAD_SIZE == 5 * 1024 * 1024:
    # 5 MB was the old default copied into many .env files; it refuses normal studio/phone photos.
    MAX_IMAGE_UPLOAD_SIZE = 15 * 1024 * 1024
DATA_UPLOAD_MAX_NUMBER_FILES = 50
# The product editor sends about 20 fields per variation (and one per attribute value / photo). Django's default
# limit of 1,000 fields stops saving a product with more than ~45 variations ("TooManyFieldsSent").
# 20,000 covers the 200-variations-per-generate limit many times over while still blocking abusive requests.
DATA_UPLOAD_MAX_NUMBER_FIELDS = int(os.getenv("DATA_UPLOAD_MAX_NUMBER_FIELDS", 20000))

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "customers:login"
LOGIN_REDIRECT_URL = "customers:account"
LOGOUT_REDIRECT_URL = "home"
CART_SESSION_KEY = "cart"
EMAIL_BACKEND = os.getenv("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "25"))
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", False)
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "H Diamond Jewellery <info@hdiamondjewellery.co.uk>")

CURRENCY_SYMBOL = "£"

ADMINS = [("Site admin", a.strip()) for a in os.getenv("DJANGO_ADMINS", "").split(",") if a.strip()]
SERVER_EMAIL = os.getenv("SERVER_EMAIL", DEFAULT_FROM_EMAIL)
PASSWORD_RESET_TIMEOUT = 60 * 60 * 24  # reset links work for 24 hours

# ---------------------------------------------------------------------------
# Security (production). All switched on automatically when DEBUG is off.
# ---------------------------------------------------------------------------
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
SESSION_COOKIE_HTTPONLY = True
if not DEBUG:
    SESSION_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    CSRF_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    # Behind nginx / a load balancer that terminates HTTPS:
    if env_bool("DJANGO_BEHIND_PROXY", True):
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_HSTS_SECONDS = int(os.getenv("DJANGO_HSTS_SECONDS", "0"))  # e.g. 31536000 once HTTPS works everywhere
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool("DJANGO_HSTS_INCLUDE_SUBDOMAINS", False)
    SECURE_HSTS_PRELOAD = False

# ---------------------------------------------------------------------------
# Logging: console always; a rotating file when LOG_DIR is set (e.g. /var/log/hdiamond).
# ---------------------------------------------------------------------------
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"standard": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "standard"},
        "mail_admins": {"class": "django.utils.log.AdminEmailHandler", "level": "ERROR", "include_html": False},
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        "django.request": {"handlers": ["console", "mail_admins"], "level": "WARNING", "propagate": False},
        "django.security": {"handlers": ["console", "mail_admins"], "level": "WARNING", "propagate": False},
    },
}
if os.getenv("LOG_DIR"):
    LOGGING["handlers"]["file"] = {
        "class": "logging.handlers.RotatingFileHandler", "formatter": "standard",
        "filename": str(Path(os.getenv("LOG_DIR")) / "hdiamond.log"), "maxBytes": 5 * 1024 * 1024, "backupCount": 5,
    }
    LOGGING["root"]["handlers"].append("file")
    for name in ("django.request", "django.security"):
        LOGGING["loggers"][name]["handlers"].append("file")



# Vercel par automatically allow
if os.getenv("VERCEL"):
    ALLOWED_HOSTS = list(ALLOWED_HOSTS) + [".vercel.app"]
    CSRF_TRUSTED_ORIGINS = list(CSRF_TRUSTED_ORIGINS) + ["https://*.vercel.app"]
