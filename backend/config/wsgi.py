import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")
application = get_wsgi_application()

# Production only: never serve traffic with a role that bypasses tenant isolation.
if os.environ["DJANGO_SETTINGS_MODULE"].endswith(".production"):
    from apps.core.checks import assert_rls_enforceable

    assert_rls_enforceable()
