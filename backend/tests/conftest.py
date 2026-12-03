import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

STRONG = "Correct-Horse-9-Battery"


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def csrf_client():
    """Client that really enforces CSRF, like a browser."""
    return APIClient(enforce_csrf_checks=True)


@pytest.fixture
def user(db):
    from apps.accounts.models import User

    return User.objects.create_user(email="Sara@Example.com", password=STRONG, name="سارة", locale="ar")


@pytest.fixture
def logged_in(client, user):
    client.post("/api/v1/auth/login/", {"email": "sara@example.com", "password": STRONG}, format="json")
    return client


# ---------------- tenancy helpers ----------------
import re  # noqa: E402

from django.core import mail  # noqa: E402
from django.utils import timezone  # noqa: E402

from apps.core.tenancy import clear_context, set_user_context, tenant_context  # noqa: E402


def make_user(email, *, verified=True, name="User"):
    from apps.accounts.models import User

    return User.objects.create_user(
        email=email, password=STRONG, name=name, email_verified_at=timezone.now() if verified else None
    )


def make_workspace(owner, name="Acme"):
    from apps.workspaces import services

    set_user_context(owner.pk)
    try:
        return services.create_workspace(user=owner, data={"name": name})
    finally:
        clear_context()


def add_member(ws, user, role):
    from apps.workspaces.models import Membership

    with tenant_context(ws.pk, user_id=ws.created_by_id):
        return Membership.objects.create(workspace=ws, user=user, role=role)


def membership(ws, user):
    from apps.workspaces.models import Membership

    with tenant_context(ws.pk, user_id=user.pk):
        return Membership.objects.for_workspace(ws).get(user=user)


def token_from_mail(message):
    return re.search(r"token=([\w-]+)", message.body).group(1)


def as_user(client, user):
    client.force_login(user)
    return client


@pytest.fixture
def world(db):
    """Workspace A (owner, admin, agent, viewer) + workspace B (its own owner) + an unrelated outsider."""
    w = type("World", (), {})()
    w.owner, w.admin = make_user("owner@a.test", name="Owner A"), make_user("admin@a.test", name="Admin A")
    w.agent, w.viewer = make_user("agent@a.test", name="Agent A"), make_user("viewer@a.test", name="Viewer A")
    w.b_owner, w.outsider = make_user("owner@b.test", name="Owner B"), make_user("nobody@c.test")
    w.a = make_workspace(w.owner, "Workspace A")
    w.b = make_workspace(w.b_owner, "Workspace B")
    for u, r in ((w.admin, "admin"), (w.agent, "agent"), (w.viewer, "viewer")):
        add_member(w.a, u, r)
    mail.outbox.clear()
    return w
