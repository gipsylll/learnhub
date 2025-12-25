from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    secret_key: str = Field(
        default="django-insecure-@+gz$+y&(3y2fcdghg(451c0e)oee$3uymby(@h&$1$w*jbt+6", alias="SECRET_KEY"
    )
    debug: bool = Field(default=True, alias="DJANGO_DEBUG")
    allowed_hosts_raw: str | None = Field(default=None, alias="DJANGO_ALLOWED_HOSTS")
    csrf_trusted_origins_raw: str | None = Field(default=None, alias="DJANGO_CSRF_TRUSTED_ORIGINS")
    database_dsn: str | None = Field(default=None, alias="DATABASE__DSN")
    postgres_ssl_mode: str | None = Field(default=None, alias="POSTGRES_SSL_MODE")
    database_engine_pool_size: int | None = Field(default=None, alias="DATABASE__ENGINE_POOL_SIZE")
    database_engine_max_overflow: int | None = Field(default=None, alias="DATABASE__ENGINE_MAX_OVERFLOW")
    database_engine_pool_ping: bool | None = Field(default=None, alias="DATABASE__ENGINE_POOL_PING")
    database_engine_pool_timeout: int | None = Field(default=None, alias="DATABASE__ENGINE_POOL_TIMEOUT")

    @property
    def allowed_hosts(self) -> list[str]:
        if not self.allowed_hosts_raw:
            return ["localhost", "127.0.0.1"]
        return [host.strip() for host in self.allowed_hosts_raw.split(",") if host.strip()]

    @property
    def csrf_trusted_origins(self) -> list[str]:
        if not self.csrf_trusted_origins_raw:
            return ["http://localhost:3000", "http://127.0.0.1:3000"]
        return [origin.strip() for origin in self.csrf_trusted_origins_raw.split(",") if origin.strip()]

    def _pool_options(self) -> dict[str, Any]:
        return {}

    def _postgres_from_dsn(self) -> dict[str, Any]:
        parsed = urlparse(self.database_dsn or "")
        if parsed.scheme not in {"postgresql", "postgres"}:
            msg = "Unsupported DATABASE__DSN scheme. Use postgresql://"
            raise ValueError(msg)
        query_params = parse_qs(parsed.query)
        options: dict[str, Any] = {key: values[-1] for key, values in query_params.items() if values}
        for legacy_key in ("pool_size", "max_overflow", "pool_timeout", "pool_pre_ping"):
            options.pop(legacy_key, None)
        options.update(self._pool_options())
        if self.postgres_ssl_mode and "sslmode" not in options:
            options["sslmode"] = self.postgres_ssl_mode
        return {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": unquote(parsed.path.lstrip("/")),
            "USER": unquote(parsed.username or ""),
            "PASSWORD": unquote(parsed.password or ""),
            "HOST": parsed.hostname or "localhost",
            "PORT": parsed.port or 5432,
            "CONN_MAX_AGE": 300,
            "OPTIONS": options,
        }

    def build_database_config(self, base_dir: Path) -> dict[str, Any]:
        if self.database_dsn:
            return self._postgres_from_dsn()
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": str(base_dir / "db.sqlite3")}


settings = AppSettings()
SECRET_KEY = settings.secret_key
DEBUG = settings.debug
ALLOWED_HOSTS: list[str] = settings.allowed_hosts
CSRF_TRUSTED_ORIGINS: list[str] = settings.csrf_trusted_origins


def environment_callback(request):
    return "Development" if DEBUG else "Production"


INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "django_filters",
    "rest_framework",
    "drf_spectacular",
    "apps.core",
    "apps.accounts",
    "apps.catalog",
    "apps.enrollments",
    "apps.assignments",
    "apps.submissions",
    "apps.certificates",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "apps.core.middleware.CsrfExemptMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "apps.urls"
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
            ]
        },
    }
]
WSGI_APPLICATION = "apps.wsgi.application"
DATABASES: dict[str, dict[str, Any]] = {"default": settings.build_database_config(BASE_DIR)}
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
DATE_INPUT_FORMATS = ["%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y", "%d/%m/%Y"]
DATETIME_INPUT_FORMATS = [
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%d.%m.%Y %H:%M:%S",
    "%d.%m.%Y %H:%M",
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%Y %H:%M",
    "%d/%m/%Y %H:%M:%S",
    "%d/%m/%Y %H:%M",
]
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.User"
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
}
CORS_ALLOWED_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding",
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
]
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = False
SESSION_COOKIE_AGE = 86400
SPECTACULAR_SETTINGS = {
    "TITLE": "Online Course Platform API",
    "DESCRIPTION": "API для платформы онлайн-курсов",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SCHEMA_PATH_PREFIX": "/api/",
}
UNFOLD = {
    "SITE_TITLE": "Online Course Platform Admin",
    "SITE_HEADER": "Course Platform Administration",
    "SITE_URL": "/",
    "SITE_ICON": None,
    "SITE_LOGO": None,
    "SITE_SYMBOL": "settings",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "ENVIRONMENT": "apps.settings.environment_callback",
    "DASHBOARD_CALLBACK": None,
    "LOGIN": {"image": None, "redirect_after": None},
    "STYLES": [],
    "SCRIPTS": [],
}
