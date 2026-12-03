"""Cross-tenant isolation matrix. EVERY workspace-scoped endpoint must appear here (enforced below)."""
import uuid

import pytest
from django.urls import get_resolver, reverse

from .conftest import as_user, membership

pytestmark = pytest.mark.django_db

# (url name, method, needs, body). `needs` = which foreign ids the path requires.
MATRIX = [
    ("workspace-detail", "get", [], None),
    ("workspace-detail", "patch", [], {"name": "pwned"}),
    ("member-list", "get", [], None),
    ("member-detail", "patch", ["member"], {"role": "viewer"}),
    ("member-detail", "delete", ["member"], None),
    ("ownership-transfer", "post", [], {"membership_id": str(uuid.uuid4())}),
    ("invitation-list", "get", [], None),
    ("invitation-list", "post", [], {"email": "x@y.test", "role": "viewer"}),
    ("invitation-detail", "delete", ["invitation"], None),
    ("audit-log", "get", [], None),
]


def build(name, ws, member=None, invitation=None):
    kw = {"workspace_id": ws.pk}
    if name == "member-detail":
        kw["member_id"] = member
    if name == "invitation-detail":
        kw["invitation_id"] = invitation
    return reverse(name, kwargs=kw)


@pytest.fixture
def foreign_ids(client, world):
    """Real ids that belong to workspace A, to be replayed against other tenants' URLs."""
    admin_a = membership(world.a, world.admin)
    as_user(client, world.owner).post(f"/api/v1/workspaces/{world.a.pk}/invitations/",
                                      {"email": "pending@x.test", "role": "viewer"}, format="json")
    inv = as_user(client, world.owner).get(f"/api/v1/workspaces/{world.a.pk}/invitations/").json()[0]["id"]
    return admin_a.pk, inv


@pytest.mark.parametrize("name,method,needs,body", MATRIX, ids=[f"{n}:{m}" for n, m, _, _ in MATRIX])
def test_outsider_gets_404_for_every_endpoint_of_another_workspace(client, world, foreign_ids, name, method, needs, body):
    member_a, inv_a = foreign_ids
    c = as_user(client, world.outsider)  # member of nothing
    r = getattr(c, method)(build(name, world.a, member_a, inv_a), body, format="json")
    assert r.status_code == 404, (name, method, r.status_code)
    assert r.json()["error"]["code"] == "not_found"


@pytest.mark.parametrize("name,method,needs,body", MATRIX, ids=[f"{n}:{m}" for n, m, _, _ in MATRIX])
def test_member_of_B_gets_404_on_workspace_A(client, world, foreign_ids, name, method, needs, body):
    member_a, inv_a = foreign_ids
    c = as_user(client, world.b_owner)  # owner of B: powerful, but only in B
    r = getattr(c, method)(build(name, world.a, member_a, inv_a), body, format="json")
    assert r.status_code == 404, (name, method, r.status_code)


@pytest.mark.parametrize("name,method,needs,body", [m for m in MATRIX if m[2]],
                         ids=[f"{n}:{m}" for n, m, k, _ in MATRIX if k])
def test_ids_from_workspace_A_are_unreachable_through_workspace_B_urls(client, world, foreign_ids, name, method, needs, body):
    """IDOR: B's owner uses B's own URL but A's member/invitation id."""
    member_a, inv_a = foreign_ids
    r = getattr(as_user(client, world.b_owner), method)(build(name, world.b, member_a, inv_a), body, format="json")
    assert r.status_code == 404, (name, method, r.status_code)
    # and nothing changed in A
    roles = {m["user"]["email"]: m["role"] for m in
             as_user(client, world.owner).get(f"/api/v1/workspaces/{world.a.pk}/members/").json()}
    assert roles["admin@a.test"] == "admin"
    assert len(as_user(client, world.owner).get(f"/api/v1/workspaces/{world.a.pk}/invitations/").json()) == 1


@pytest.mark.parametrize("name,method,needs,body", MATRIX, ids=[f"{n}:{m}" for n, m, _, _ in MATRIX])
def test_anonymous_gets_401_everywhere(client, world, foreign_ids, name, method, needs, body):
    from rest_framework.test import APIClient

    member_a, inv_a = foreign_ids
    anon = APIClient()  # the shared `client` was logged in by the foreign_ids fixture
    assert getattr(anon, method)(build(name, world.a, member_a, inv_a), body, format="json").status_code == 401


def test_listing_never_leaks_other_tenants(client, world):
    for user, ws_name in ((world.b_owner, "Workspace B"), (world.owner, "Workspace A")):
        c = as_user(client, user)
        names = [w["name"] for w in c.get("/api/v1/workspaces/").json()]
        assert names == [ws_name]


def test_matrix_covers_every_workspace_scoped_url_pattern():
    """Add an endpoint under /workspaces/<id>/ without a row in MATRIX and this test fails."""
    import apps.workspaces.urls as ws_urls

    scoped = {p.name for p in ws_urls.urlpatterns if "workspace_id" in str(p.pattern)}
    covered = {n for n, *_ in MATRIX}
    assert scoped == covered, f"endpoints missing isolation tests: {scoped - covered}"
    assert get_resolver()  # url conf importable
