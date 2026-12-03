"""Settings for automated tests / CI. Synthetic data only, no external services besides the DB."""
from .base import *  # noqa: F403

SECRET_KEY = "insecure-ci-key-not-secret"  # noqa: S105
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
CELERY_TASK_ALWAYS_EAGER = True
FRONTEND_URL = "http://frontend.test"
# Fast hasher for tests only (hundreds of users are created); production Argon2 config is asserted separately.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
