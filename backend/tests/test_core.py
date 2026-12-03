from unittest import mock

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import override_settings

from apps.core.tasks import ping

pytestmark = pytest.mark.django_db


def test_health_ok(client):
    r = client.get("/api/v1/health/")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "checks": {"database": "ok", "cache": "ok"}}


def test_health_degraded_returns_503_without_internals(client):
    with mock.patch("apps.core.views.check_database", return_value=False):
        r = client.get("/api/v1/health/")
    assert r.status_code == 503
    assert r.json()["status"] == "degraded"
    assert "Traceback" not in r.content.decode()


def test_request_id_generated_and_echoed(client):
    assert len(client.get("/api/v1/health/")["X-Request-ID"]) >= 32
    r = client.get("/api/v1/health/", HTTP_X_REQUEST_ID="my-trace-12345")
    assert r["X-Request-ID"] == "my-trace-12345"
    r = client.get("/api/v1/health/", HTTP_X_REQUEST_ID="bad id with spaces!")
    assert r["X-Request-ID"] != "bad id with spaces!"


def test_unknown_api_path_uses_error_envelope(client):
    r = client.get("/api/v1/nope/")
    assert r.status_code == 404
    err = r.json()["error"]
    assert err["code"] == "not_found" and err["request_id"] == r["X-Request-ID"]


def test_method_not_allowed_envelope(client):
    r = client.post("/api/v1/health/")
    assert r.status_code == 405
    assert r.json()["error"]["code"] == "method_not_allowed"


def test_schema_served_and_has_auth_paths(client):
    r = client.get("/api/v1/schema/")
    assert r.status_code == 200
    assert "/api/v1/auth/login/" in r.content.decode()


def test_celery_ping_eager():
    assert ping.delay().get() == "pong"


def test_production_password_hasher_is_argon2():
    from django.contrib.auth.hashers import make_password

    from config.settings import base

    assert base.PASSWORD_HASHERS[0].endswith("Argon2PasswordHasher")
    with override_settings(PASSWORD_HASHERS=base.PASSWORD_HASHERS):
        assert make_password("a-long-enough-pass").startswith("argon2$")


def test_user_email_unique_case_insensitive():
    User = get_user_model()
    u = User.objects.create_user(email=" A@B.com ", password="x" * 12, name="n")
    assert u.email == "a@b.com"
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create(email="A@b.COM", name="dup")


def test_production_settings_require_secret_key():
    import importlib
    import sys

    sys.modules.pop("config.settings.production", None)
    with mock.patch.dict("os.environ", {"EMAIL_URL": "consolemail://"}, clear=False):
        with mock.patch("environ.Env.__call__", return_value=None):
            with pytest.raises(RuntimeError):
                importlib.import_module("config.settings.production")
    sys.modules.pop("config.settings.production", None)
    override_settings()  # no-op, keeps import used
