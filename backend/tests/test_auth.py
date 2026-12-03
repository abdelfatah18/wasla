import re

import pytest
from django.core import mail
from rest_framework.throttling import ScopedRateThrottle

from .conftest import STRONG

pytestmark = pytest.mark.django_db
A = "/api/v1/auth/"


def post(client, path, data=None):
    return client.post(A + path, data or {}, format="json")


def link_params(message):
    m = re.search(r"uid=([^&\s]+)&token=([^\s]+)", message.body)
    return {"uid": m.group(1), "token": m.group(2)}


# ---------- register ----------
def test_register_creates_user_and_sends_arabic_verification(client):
    from apps.accounts.models import User

    r = post(client, "register/", {"email": "New@Example.com", "name": "منى", "password": STRONG})
    assert r.status_code == 202
    u = User.objects.get(email="new@example.com")
    assert u.locale == "ar" and not u.is_email_verified
    assert len(mail.outbox) == 1 and mail.outbox[0].to == ["new@example.com"]
    assert "تأكيد" in mail.outbox[0].subject
    assert "http://frontend.test/verify-email?uid=" in mail.outbox[0].body


def test_register_english_locale(client):
    post(client, "register/", {"email": "e@example.com", "name": "Eve", "password": STRONG, "locale": "en"})
    assert mail.outbox[0].subject == "Verify your WASLA email"


def test_register_existing_email_is_indistinguishable(client, user):
    from apps.accounts.models import User

    r = post(client, "register/", {"email": "SARA@example.com", "name": "x", "password": STRONG})
    assert r.status_code == 202 and r.content == b""
    assert User.objects.count() == 1
    assert len(mail.outbox) == 1 and "محاولة تسجيل" in mail.outbox[0].subject


@pytest.mark.parametrize("pw", ["short1", "1234567890123", "password1234", "sara@example"])
def test_register_rejects_weak_passwords(client, pw):
    r = post(client, "register/", {"email": "sara2@example.com", "name": "S", "password": pw})
    assert r.status_code == 400
    err = r.json()["error"]
    assert err["code"] == "validation_error" and err["details"]["password"]  # attached to the field
    assert "non_field_errors" not in err["details"]
    assert not mail.outbox


def test_register_invalid_email_and_locale(client):
    r = post(client, "register/", {"email": "nope", "name": "S", "password": STRONG, "locale": "fr"})
    assert r.status_code == 400
    assert {"email", "locale"} <= set(r.json()["error"]["details"])


# ---------- login / logout / me ----------
def test_login_me_logout_flow(client, user):
    r = post(client, "login/", {"email": "SARA@example.com", "password": STRONG})
    assert r.status_code == 200 and r.json()["email"] == "sara@example.com"
    assert "password" not in r.json()
    cookie = r.cookies["wasla_sessionid"]
    assert cookie["httponly"] and cookie["samesite"] == "Lax"
    assert client.get(A + "me/").json()["name"] == "سارة"
    assert post(client, "logout/").status_code == 204
    assert client.get(A + "me/").status_code == 401


def test_login_wrong_password_and_unknown_user_same_response(client, user):
    a = post(client, "login/", {"email": "sara@example.com", "password": "wrong-wrong-1"})
    b = post(client, "login/", {"email": "ghost@example.com", "password": "wrong-wrong-1"})
    assert a.status_code == b.status_code == 401
    assert a.json()["error"]["code"] == b.json()["error"]["code"] == "invalid_credentials"
    assert a.json()["error"]["message"] == b.json()["error"]["message"]


def test_inactive_user_cannot_login(client, user):
    user.is_active = False
    user.save()
    assert post(client, "login/", {"email": user.email, "password": STRONG}).status_code == 401


def test_unauthenticated_me_is_401_with_envelope(client):
    r = client.get(A + "me/")
    assert r.status_code == 401 and r["WWW-Authenticate"] == "Session"
    err = r.json()["error"]
    assert err["code"] == "not_authenticated" and err["request_id"]


def test_login_throttled(client, user):
    codes = [post(client, "login/", {"email": user.email, "password": "bad-bad-bad-1"}).status_code
             for _ in range(11)]
    assert codes[:10] == [401] * 10 and codes[10] == 429
    r = post(client, "login/", {"email": user.email, "password": STRONG})
    assert r.json()["error"]["code"] == "throttled"
    assert "retry_after" in r.json()["error"]["details"]
    assert ScopedRateThrottle.THROTTLE_RATES["auth_login"] == "10/min"


def test_throttle_ignores_spoofed_x_forwarded_for(client, user):
    for i in range(10):
        client.post(A + "login/", {"email": user.email, "password": "bad-bad-bad-1"}, format="json",
                    HTTP_X_FORWARDED_FOR=f"10.0.0.{i}")
    r = client.post(A + "login/", {"email": user.email, "password": "bad-bad-bad-1"}, format="json",
                    HTTP_X_FORWARDED_FOR="10.9.9.9")
    assert r.status_code == 429


def test_me_patch_updates_name_locale_but_not_email(logged_in):
    r = logged_in.patch(A + "me/", {"name": "Sara K", "locale": "en", "email": "evil@x.com"}, format="json")
    assert r.status_code == 200
    assert r.json()["name"] == "Sara K" and r.json()["locale"] == "en"
    assert r.json()["email"] == "sara@example.com"
    assert logged_in.patch(A + "me/", {"locale": "fr"}, format="json").status_code == 400


# ---------- CSRF ----------
def test_csrf_enforced_for_login_and_authenticated_posts(csrf_client, user):
    creds = {"email": user.email, "password": STRONG}
    r = csrf_client.post(A + "login/", creds, format="json")
    assert r.status_code == 403 and r.json()["error"]["code"] == "csrf_failed"

    token = csrf_client.get(A + "csrf/").json()["csrf_token"]
    r = csrf_client.post(A + "login/", creds, format="json", HTTP_X_CSRFTOKEN=token)
    assert r.status_code == 200

    r = csrf_client.post(A + "logout/", format="json")
    assert r.status_code == 403 and r.json()["error"]["code"] == "csrf_failed"
    token = csrf_client.get(A + "csrf/").json()["csrf_token"]
    assert csrf_client.post(A + "logout/", format="json", HTTP_X_CSRFTOKEN=token).status_code == 204


# ---------- password change ----------
def test_password_change(logged_in, user):
    bad = post(logged_in, "password/change/", {"old_password": "nope-nope-1", "new_password": "Another-Strong-77"})
    assert bad.status_code == 400 and "old_password" in bad.json()["error"]["details"]
    weak = post(logged_in, "password/change/", {"old_password": STRONG, "new_password": "123"})
    assert weak.status_code == 400 and "new_password" in weak.json()["error"]["details"]
    ok = post(logged_in, "password/change/", {"old_password": STRONG, "new_password": "Another-Strong-77"})
    assert ok.status_code == 204
    assert logged_in.get(A + "me/").status_code == 200  # current session kept
    user.refresh_from_db()
    assert user.check_password("Another-Strong-77")


# ---------- password reset ----------
def test_reset_request_same_response_for_unknown_email(client, user):
    a = post(client, "password/reset/", {"email": "sara@example.com"})
    b = post(client, "password/reset/", {"email": "ghost@example.com"})
    assert a.status_code == b.status_code == 204 and a.content == b.content
    assert len(mail.outbox) == 1 and mail.outbox[0].to == ["sara@example.com"]


def test_reset_confirm_changes_password_single_use_and_kills_sessions(client, user):
    other = type(client)()
    other.post(A + "login/", {"email": user.email, "password": STRONG}, format="json")
    assert other.get(A + "me/").status_code == 200

    post(client, "password/reset/", {"email": user.email})
    params = link_params(mail.outbox[0])
    new = "Brand-New-Pass-42"
    assert post(client, "password/reset/confirm/", {**params, "new_password": new}).status_code == 204
    user.refresh_from_db()
    assert user.check_password(new)
    assert other.get(A + "me/").status_code == 401  # old session invalidated
    again = post(client, "password/reset/confirm/", {**params, "new_password": "Yet-Another-Pass-1"})
    assert again.status_code == 400 and again.json()["error"]["details"]["token"]
    assert post(client, "login/", {"email": user.email, "password": new}).status_code == 200


def test_reset_confirm_rejects_bad_token_and_weak_password(client, user):
    assert post(client, "password/reset/confirm/",
                {"uid": "zzz", "token": "bad", "new_password": STRONG}).status_code == 400
    post(client, "password/reset/", {"email": user.email})
    params = link_params(mail.outbox[0])
    r = post(client, "password/reset/confirm/", {**params, "new_password": "123"})
    assert r.status_code == 400 and "new_password" in r.json()["error"]["details"]
    user.refresh_from_db()
    assert user.check_password(STRONG)


# ---------- email verification ----------
def test_email_verification_flow(logged_in, user, client):
    assert logged_in.get(A + "me/").json()["email_verified"] is False
    assert post(logged_in, "email/verify/request/").status_code == 204
    params = link_params(mail.outbox[0])
    anon = type(client)()
    assert post(anon, "email/verify/confirm/", params).status_code == 204
    assert logged_in.get(A + "me/").json()["email_verified"] is True
    assert post(anon, "email/verify/confirm/", params).status_code == 400  # single-use
    mail.outbox.clear()
    assert post(logged_in, "email/verify/request/").status_code == 204
    assert not mail.outbox  # already verified -> nothing sent


def test_verify_request_requires_login_and_bad_token_rejected(client):
    assert post(client, "email/verify/request/").status_code == 401
    r = post(client, "email/verify/confirm/", {"uid": "abc", "token": "def"})
    assert r.status_code == 400


def test_validation_messages_follow_accept_language(client):
    body = {"email": "x@example.com", "name": "S", "password": "123"}
    ar = client.post(A + "register/", body, format="json", HTTP_ACCEPT_LANGUAGE="ar")
    en = client.post(A + "register/", body, format="json", HTTP_ACCEPT_LANGUAGE="en")
    ar_msg = " ".join(ar.json()["error"]["details"]["password"])
    en_msg = " ".join(en.json()["error"]["details"]["password"])
    assert any("\u0600" <= ch <= "\u06ff" for ch in ar_msg)
    assert not any("\u0600" <= ch <= "\u06ff" for ch in en_msg)
