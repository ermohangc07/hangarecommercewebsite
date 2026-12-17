"""
Django settings for the Hangar store.

Configuration is read from environment variables (or a local ``.env`` file)
through python-decouple. See ``.env.example`` for every supported option.
"""
import os
from pathlib import Path

import dj_database_url
from decouple import Csv, config
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Vercel sets VERCEL=1 during builds and at runtime. Its filesystem is read-only
# apart from /tmp, so a few settings below adapt to it.
ON_VERCEL = bool(os.environ.get("VERCEL"))
# Demo mode: shows a banner, turns off avatar uploads and lets the app create
# and seed its own database on start. On by default on Vercel.
DEMO_MODE = config("DEMO_MODE", default=ON_VERCEL, cast=bool)

# --------------------------------------------------------------------------
# Core
# --------------------------------------------------------------------------
DEBUG = config("DEBUG", default=False, cast=bool)

_DEV_SECRET_KEY = "django-insecure-dev-only-change-me"
SECRET_KEY = config("SECRET_KEY", default=_DEV_SECRET_KEY)
# On Vercel, SECRET_KEY can be left unset: the build (where Vercel sets CI=1)
# generates a random key into a file that ships inside the deployment bundle,
# never in git or the CDN, and the running app reads it back. Sessions then
# last until the next deploy. Setting SECRET_KEY in Vercel overrides this.
_VERCEL_KEY_FILE = BASE_DIR / ".vercel-secret-key"
_VERCEL_BUILD = ON_VERCEL and os.environ.get("CI", "").lower() not in ("", "0", "false")
SECRET_KEY_MISSING = False
if not DEBUG and SECRET_KEY == _DEV_SECRET_KEY:
    if ON_VERCEL:
        if _VERCEL_BUILD and not _VERCEL_KEY_FILE.exists():
            from django.core.management.utils import get_random_secret_key

            try:
                _VERCEL_KEY_FILE.write_text(get_random_secret_key())
            except OSError:
                pass
        try:
            SECRET_KEY = _VERCEL_KEY_FILE.read_text().strip()
        except OSError:
            SECRET_KEY = ""
        if not SECRET_KEY:
            # Hangar/wsgi.py answers every request with a page that says the key
            # is missing, so this throwaway key never signs anything.
            from django.core.management.utils import get_random_secret_key

            SECRET_KEY = get_random_secret_key()
            SECRET_KEY_MISSING = True
    else:
        raise ImproperlyConfigured(
            "SECRET_KEY must be set when DEBUG is False. Copy .env.example to .env "
            "and set a long random value."
        )

ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())
CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", default="", cast=Csv())

if ON_VERCEL:
    # Production, preview and branch URLs all live under .vercel.app. Custom
    # domains go in ALLOWED_HOSTS / CSRF_TRUSTED_ORIGINS as usual.
    ALLOWED_HOSTS += [".vercel.app"]
    CSRF_TRUSTED_ORIGINS += ["https://*.vercel.app"]
    for _var in ("VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_URL", "VERCEL_BRANCH_URL"):
        if os.environ.get(_var):
            ALLOWED_HOSTS.append(os.environ[_var])
            CSRF_TRUSTED_ORIGINS.append(f"https://{os.environ[_var]}")

# --------------------------------------------------------------------------
# Applications
# --------------------------------------------------------------------------
INSTALLED_APPS = [
    "shop.apps.ShopConfig",
    "authy.apps.AuthyConfig",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "Hangar.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.media",
                "shop.context_processors.store",
            ],
        },
    },
]

WSGI_APPLICATION = "Hangar.wsgi.application"

# --------------------------------------------------------------------------
# Database
# --------------------------------------------------------------------------
# DATABASE_URL (for example a Neon Postgres added from the Vercel dashboard)
# wins. Without it, Vercel falls back to a throwaway SQLite file in /tmp that
# Hangar/demo.py creates and seeds on start, and local development uses
# db.sqlite3 in the project folder.
DATABASE_URL = config("DATABASE_URL", default="")
if DATABASE_URL:
    DATABASES = {"default": dj_database_url.parse(DATABASE_URL, conn_max_age=60, conn_health_checks=True)}
elif ON_VERCEL:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": "/tmp/hangar-demo.sqlite3"}}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# A throwaway SQLite file is per server instance, so keep sessions (the cart,
# sign-in) in a signed cookie that every instance can read.
EPHEMERAL_DATABASE = ON_VERCEL and not DATABASE_URL
if EPHEMERAL_DATABASE:
    SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"

# --------------------------------------------------------------------------
# Auth
# --------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "sign-in"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

# --------------------------------------------------------------------------
# Internationalisation
# --------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = config("TIME_ZONE", default="Asia/Kathmandu")
USE_I18N = True
USE_TZ = True

# --------------------------------------------------------------------------
# Static & media
# --------------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

if ON_VERCEL:
    # No writable disk for uploads. The demo product photos are committed under
    # static/demo-media/ and served from Vercel's CDN with the other static files.
    MEDIA_URL = f"{STATIC_URL}demo-media/"
    MEDIA_ROOT = BASE_DIR / "static" / "demo-media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --------------------------------------------------------------------------
# Store
# --------------------------------------------------------------------------
STORE_NAME = config("STORE_NAME", default="Hangar")
STORE_CURRENCY = config("STORE_CURRENCY", default="Rs.")
# Orders at or above this subtotal ship free; below it a flat fee applies.
FREE_SHIPPING_THRESHOLD = config("FREE_SHIPPING_THRESHOLD", default=5000, cast=int)
SHIPPING_FEE = config("SHIPPING_FEE", default=150, cast=int)

# --------------------------------------------------------------------------
# Production hardening (active whenever DEBUG is False)
# --------------------------------------------------------------------------
if not DEBUG:
    SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", default=True, cast=bool)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    X_FRAME_OPTIONS = "DENY"
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
