from .base import *  # noqa: F403

DEBUG = True
SECRET_KEY = SECRET_KEY or "insecure-local-dev-key-do-not-use-in-production"  # noqa: S105,F405
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
