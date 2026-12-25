"""Settings for the Branch Inventory application.

Everything that differs between installations comes from the environment (see
.env.example); everything an administrator may change while the application is
running lives in core.models.SiteSettings.
"""
from pathlib import Path

from .env import env, env_bool, optional_secret, secret

BASE_DIR = Path(__file__).resolve().parent.parent
APP_VERSION = "1.6.1"

DEBUG = env_bool("DJANGO_DEBUG", False)
SECRET_KEY = secret("DJANGO_SECRET_KEY")
# Separate from SECRET_KEY so either can be rotated without the other.
FIELD_ENCRYPTION_KEY = secret("FIELD_ENCRYPTION_KEY")

SITE_HOST = env("SITE_HOST", "localhost")
EXTRA_HOSTS = [h.strip().lower() for h in env("EXTRA_HOSTS").split(",") if h.strip()]
# Administrators can add names in the browser, so core.middleware.HostMiddleware does the checking.
ALLOWED_HOSTS = ["*"]
HTTPS_PORT = env("HTTPS_PORT", "443")

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    "core",
    "accounts",
    "audit",
    "inventory",
    "documents",
]

MIDDLEWARE = [
    "core.middleware.ClosedMiddleware",  # before anything that needs the database
    "core.middleware.HostMiddleware",  # nothing after this may see a request for an unknown host
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "core.middleware.SecurityHeadersMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "core.middleware.ClientAddressMiddleware",
    "accounts.middleware.DeviceMiddleware",
    # Every view needs a signed-in user unless it is explicitly exempted.
    "django.contrib.auth.middleware.LoginRequiredMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core.middleware.ActorMiddleware",
    "accounts.middleware.AccountPolicyMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {
        "context_processors": [
            "django.template.context_processors.request",
            "django.contrib.auth.context_processors.auth",
            "django.contrib.messages.context_processors.messages",
            "core.context.site",
        ],
        "builtins": ["core.templatetags.ui"],
    },
}]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": env("DB_HOST", "db"),
        "PORT": env("DB_PORT", "5432"),
        "NAME": env("DB_NAME", "inventory"),
        "USER": env("DB_USER", "inventory"),
        "PASSWORD": secret("DB_PASSWORD"),
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": {"connect_timeout": 5},
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Authentication -------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = ["accounts.backends.UsernameOrEmailBackend"]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",  # Argon2id
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "accounts.validators.AccountSimilarityValidator"},
    {"NAME": "accounts.validators.PaddedUsernameValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"

# --- Sessions, cookies, transport ----------------------------------------
SECURE_COOKIES = not DEBUG
SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_ABSOLUTE_HOURS = int(env("SESSION_ABSOLUTE_HOURS", "12"))
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = SECURE_COOKIES
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SECURE = SECURE_COOKIES
CSRF_COOKIE_SAMESITE = "Strict"
CSRF_FAILURE_VIEW = "core.views.csrf_failure"
SECURE_REDIRECT_EXEMPT = [r"^healthz$", r"^address-ok$"]  # the containers ask over plain HTTP
if SECURE_COOKIES:
    # The __Host- prefix makes browsers reject the cookie unless it is Secure,
    # host-only and set for the whole site.
    SESSION_COOKIE_NAME = "__Host-session"
    CSRF_COOKIE_NAME = "__Host-csrf"
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = int(env("HSTS_SECONDS", "31536000"))
# Only the bundled reverse proxy can reach the application container.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
TRUST_PROXY_HEADERS = env_bool("TRUST_PROXY_HEADERS", True)
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

# --- Files ----------------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = env("STATIC_ROOT", str(BASE_DIR / "staticfiles"))
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_ROOT = env("MEDIA_ROOT", str(BASE_DIR.parent / "data" / "media"))
BACKUP_ROOT = env("BACKUP_ROOT", str(BASE_DIR.parent / "data" / "backups"))
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage",
                "OPTIONS": {"location": MEDIA_ROOT, "file_permissions_mode": 0o640}},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
                    if not DEBUG else "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
# Large uploads are parked next to the media, because /tmp is small in the container.
_incoming = Path(MEDIA_ROOT) / "incoming"
try:
    _incoming.mkdir(parents=True, exist_ok=True)
    FILE_UPLOAD_TEMP_DIR = str(_incoming)
except OSError:
    pass  # containers without the media volume (migrate, mailer) never receive uploads
MAX_RESTORE_MB = 1024
MAX_UPLOAD_MB = int(env("MAX_UPLOAD_MB", "10"))
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # form data; files have their own limit
DATA_UPLOAD_MAX_NUMBER_FIELDS = 5000  # the largest pack has a tick for each of its rows

# --- Email ------------------------------------------------------------------
# Only used for sending reports. The web container just queues them; the "mailer"
# container, which exists only when email is switched on, delivers them.
EMAIL_HOST = env("MAIL_HOST")
MAIL_ENABLED = bool(EMAIL_HOST)
EMAIL_PORT = int(env("MAIL_PORT", "587"))
EMAIL_HOST_USER = env("MAIL_USER")
EMAIL_HOST_PASSWORD = optional_secret("MAIL_PASSWORD")
EMAIL_USE_TLS = env("MAIL_SECURITY", "starttls") == "starttls"
EMAIL_USE_SSL = env("MAIL_SECURITY", "starttls") == "ssl"
EMAIL_TIMEOUT = 20
DEFAULT_FROM_EMAIL = env("MAIL_FROM", "inventory@localhost")

# --- Language and time ----------------------------------------------------
LANGUAGE_CODE = "en-gb"
TIME_ZONE = env("TIME_ZONE", "UTC")
USE_I18N = True
USE_TZ = True

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"line": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "line"}},
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "fontTools": {"level": "WARNING"}, "weasyprint": {"level": "ERROR"},
        "django": {"handlers": ["console"], "level": "INFO", "propagate": False}},
}
SILENCED_SYSTEM_CHECKS = [
    "auth.W004",  # usernames are unique regardless of case, through a database constraint
    "security.W005",  # HSTS for subdomains is not ours to decide on a shared LAN domain
    "security.W021",  # nor is HSTS preloading
]
