import pytest
from django.core import mail
from rest_framework.throttling import ScopedRateThrottle

from .conftest import as_user, make_user, membership, token_from_mail

pytestmark = pytest.mark.django_db
W = "/api/v1/workspaces/"


def url(ws, tail=""):
    return f"{W}{ws.pk}/{tail}"


# ---------------- create / list / detail ----------------
def test_create_requires_verified_email(client):
    u = make_user("new@x.test", verified=False)
    r = as_user(client, u).post(W, {"name": "Shop"}, format="json")
    assert r.status_code == 403 and r.json()["error"]["code"] == "email_not_verified"


def test_create_makes_creator_owner_and_audits(client):
    u = make_user("founder@x.test")
    r = as_user(client, u).post(W, {"name": "  Nile Shop ", "industry": "retail"}, format="json")
    assert r.status_code == 201
    body = r.json()
    assert body["name"] == "Nile Shop" and body["my_role"] == "owner"
    assert body["data_region"] == "eg" and body["timezone"] == "Africa/Cairo" and body["default_locale"] == "ar"
    log = client.get(f"{W}{body['id']}/audit-log/").json()
    assert [e["action"] for e in log["results"]] == ["workspace.created"]


def test_create_validation(client):
    c = as_user(client, make_user("v@x.test"))
    for bad in ({"name": "x"}, {"name": "ok", "timezone": "Mars/Base"}, {"name": "ok", "country": "EGY"},
                {"name": "ok", "default_locale": "fr"}, {}):
        r = c.post(W, bad, format="json")
        assert r.status_code == 400 and r.json()["error"]["code"] == "validation_error", bad


def test_list_returns_only_my_workspaces_with_my_role(client, world):
    data = as_user(client, world.admin).get(W).json()
    assert [(w["name"], w["my_role"]) for w in data] == [("Workspace A", "admin")]
    assert as_user(client, world.outsider).get(W).json() == []


def test_user_in_two_workspaces_sees_both(client, world):
    from .conftest import add_member

    add_member(world.b, world.admin, "agent")
    data = as_user(client, world.admin).get(W).json()
    assert {(w["name"], w["my_role"]) for w in data} == {("Workspace A", "admin"), ("Workspace B", "agent")}


def test_detail_for_member_and_404_for_non_member(client, world):
    assert as_user(client, world.viewer).get(url(world.a)).status_code == 200
    r = as_user(client, world.outsider).get(url(world.a))
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"


def test_unauthenticated_is_401(client, world):
    assert client.get(url(world.a)).status_code == 401
    assert client.get(W).status_code == 401


def test_create_is_throttled(client):
    c = as_user(client, make_user("spam@x.test"))
    codes = [c.post(W, {"name": f"Shop {i}"}, format="json").status_code for i in range(11)]
    assert codes[:10] == [201] * 10 and codes[10] == 429
    assert ScopedRateThrottle.THROTTLE_RATES["ws_create"] == "10/hour"


# ---------------- update ----------------
@pytest.mark.parametrize("who,expected", [("owner", 200), ("admin", 200), ("agent", 403), ("viewer", 403)])
def test_patch_permissions(client, world, who, expected):
    r = as_user(client, getattr(world, who)).patch(url(world.a), {"name": "Renamed"}, format="json")
    assert r.status_code == expected


def test_patch_updates_profile_and_audits_changed_fields(client, world):
    c = as_user(client, world.owner)
    r = c.patch(url(world.a), {"timezone": "Asia/Riyadh", "industry": "clinic"}, format="json")
    assert r.status_code == 200 and r.json()["timezone"] == "Asia/Riyadh"
    entry = c.get(url(world.a, "audit-log/")).json()["results"][0]
    assert entry["action"] == "workspace.updated" and entry["metadata"] == {"fields": ["industry", "timezone"]}


def test_mass_assignment_is_ignored(client, world):
    c = as_user(client, world.owner)
    before = c.get(url(world.a)).json()
    r = c.patch(url(world.a), {"id": str(world.b.pk), "data_region": "xx", "created_by": str(world.outsider.pk),
                               "my_role": "viewer", "created_at": "2000-01-01T00:00:00Z"}, format="json")
    after = r.json()
    for k in ("id", "data_region", "created_at", "my_role"):
        assert after[k] == before[k], k
    world.a.refresh_from_db() if False else None  # (created_by is not exposed; DB-level check below)
    from apps.core.tenancy import tenant_context
    from apps.workspaces.models import Workspace

    with tenant_context(world.a.pk):
        assert Workspace.objects.get(pk=world.a.pk).created_by_id == world.owner.pk


# ---------------- members ----------------
def members(client, user, ws):
    return as_user(client, user).get(url(ws, "members/"))


def test_any_member_can_list_members_without_secrets(client, world):
    r = members(client, world.viewer, world.a)
    assert r.status_code == 200
    rows = r.json()
    assert sorted(m["role"] for m in rows) == ["admin", "agent", "owner", "viewer"]
    assert set(rows[0]["user"]) == {"id", "name", "email"}  # no password hash, no flags


def _target(world, actor, target):
    """Membership of the target role; when actor and target are the same role use a *different* person."""
    from .conftest import add_member

    if actor == target:
        other = make_user(f"other-{target}@a.test")
        return add_member(world.a, other, target)
    return membership(world.a, getattr(world, target))


@pytest.mark.parametrize("actor,target,new,expected", [
    ("owner", "agent", "admin", 200), ("owner", "viewer", "agent", 200), ("owner", "admin", "viewer", 200),
    ("admin", "agent", "viewer", 200), ("admin", "viewer", "agent", 200),
    ("admin", "agent", "admin", 403),      # admins can't create admins
    ("admin", "admin", "agent", 403),      # nor manage other admins (only the owner can)
    ("agent", "viewer", "agent", 403), ("viewer", "agent", "viewer", 403),
])
def test_role_change_matrix(client, world, actor, target, new, expected):
    t = _target(world, actor, target)
    r = as_user(client, getattr(world, actor)).patch(url(world.a, f"members/{t.pk}/"), {"role": new}, format="json")
    assert r.status_code == expected, r.json()


def test_cannot_assign_owner_or_touch_owner_or_self(client, world):
    owner_m = membership(world.a, world.owner)
    admin_m = membership(world.a, world.admin)
    c = as_user(client, world.owner)
    assert c.patch(url(world.a, f"members/{admin_m.pk}/"), {"role": "owner"}, format="json").status_code == 400
    own = c.patch(url(world.a, f"members/{owner_m.pk}/"), {"role": "admin"}, format="json")
    assert own.status_code == 400 and own.json()["error"]["code"] == "cannot_change_own_role"
    r = as_user(client, world.admin).patch(url(world.a, f"members/{owner_m.pk}/"), {"role": "viewer"}, format="json")
    assert r.status_code == 403 and r.json()["error"]["code"] == "owner_protected"


@pytest.mark.parametrize("actor,target,expected", [
    ("owner", "admin", 204), ("owner", "agent", 204), ("admin", "agent", 204), ("admin", "viewer", 204),
    ("admin", "admin", 403), ("agent", "viewer", 403), ("viewer", "agent", 403),
])
def test_remove_member_matrix(client, world, actor, target, expected):
    t = _target(world, actor, target)
    r = as_user(client, getattr(world, actor)).delete(url(world.a, f"members/{t.pk}/"))
    assert r.status_code == expected
    if expected == 204:
        assert t.user_id not in [m["user"]["id"] for m in members(client, world.owner, world.a).json()]


def test_owner_cannot_be_removed_and_cannot_leave(client, world):
    owner_m = membership(world.a, world.owner)
    for who in (world.owner, world.admin):
        r = as_user(client, who).delete(url(world.a, f"members/{owner_m.pk}/"))
        assert r.status_code == 403 and r.json()["error"]["code"] == "owner_protected"


def test_member_can_leave_and_loses_access(client, world):
    m = membership(world.a, world.agent)
    assert as_user(client, world.agent).delete(url(world.a, f"members/{m.pk}/")).status_code == 204
    assert client.get(url(world.a)).status_code == 404
    actions = [e["action"] for e in as_user(client, world.owner).get(url(world.a, "audit-log/")).json()["results"]]
    assert "member.left" in actions


def test_transfer_ownership(client, world):
    admin_m, owner_m = membership(world.a, world.admin), membership(world.a, world.owner)
    # only to an admin, only by the owner
    agent_m = membership(world.a, world.agent)
    assert as_user(client, world.owner).post(url(world.a, "ownership/transfer/"),
                                             {"membership_id": str(agent_m.pk)}, format="json").json()["error"]["code"] \
        == "invalid_transfer_target"
    assert as_user(client, world.admin).post(url(world.a, "ownership/transfer/"),
                                             {"membership_id": str(admin_m.pk)}, format="json").status_code == 403
    r = as_user(client, world.owner).post(url(world.a, "ownership/transfer/"),
                                          {"membership_id": str(admin_m.pk)}, format="json")
    assert r.status_code == 204
    roles = {m["user"]["email"]: m["role"] for m in members(client, world.admin, world.a).json()}
    assert roles["admin@a.test"] == "owner" and roles["owner@a.test"] == "admin"
    assert sum(1 for v in roles.values() if v == "owner") == 1
    # the former owner is now an ordinary admin: can no longer transfer
    assert as_user(client, world.owner).post(url(world.a, "ownership/transfer/"),
                                             {"membership_id": str(owner_m.pk)}, format="json").status_code == 403


# ---------------- invitations ----------------
def invite(client, user, ws, email="new@x.test", role="agent"):
    return as_user(client, user).post(url(ws, "invitations/"), {"email": email, "role": role}, format="json")


def test_invite_flow_end_to_end(client, world):
    r = invite(client, world.admin, world.a, "Newbie@X.test", "agent")
    assert r.status_code == 201 and r.json()["status"] == "pending" and "token" not in r.json()
    assert len(mail.outbox) == 1 and mail.outbox[0].to == ["newbie@x.test"]
    assert "تمت دعوتك" in mail.outbox[0].body  # workspace default_locale = ar
    token = token_from_mail(mail.outbox[0])

    newbie = make_user("newbie@x.test")
    acc = as_user(client, newbie).post("/api/v1/invitations/accept/", {"token": token}, format="json")
    assert acc.status_code == 200 and acc.json() == {"workspace_id": str(world.a.pk), "role": "agent"}
    assert as_user(client, newbie).get(url(world.a)).json()["my_role"] == "agent"
    # single use
    again = as_user(client, newbie).post("/api/v1/invitations/accept/", {"token": token}, format="json")
    assert again.status_code == 400 and again.json()["error"]["code"] == "invalid_invitation"
    statuses = {i["email"]: i["status"] for i in as_user(client, world.owner).get(url(world.a, "invitations/")).json()}
    assert statuses["newbie@x.test"] == "accepted"


def test_token_is_never_stored_in_clear(client, world):
    invite(client, world.owner, world.a, "h@x.test", "viewer")
    token = token_from_mail(mail.outbox[0])
    from apps.core.tenancy import tenant_context
    from apps.workspaces.models import Invitation

    with tenant_context(world.a.pk):
        inv = Invitation.objects.for_workspace(world.a).get(email="h@x.test")
    assert token not in (inv.token_hash, inv.email) and len(inv.token_hash) == 64


@pytest.mark.parametrize("actor,role,expected", [
    ("owner", "admin", 201), ("owner", "viewer", 201), ("admin", "agent", 201), ("admin", "viewer", 201),
    ("admin", "admin", 403), ("agent", "viewer", 403), ("viewer", "viewer", 403),
])
def test_invite_permissions(client, world, actor, role, expected):
    assert invite(client, getattr(world, actor), world.a, "p@x.test", role).status_code == expected


def test_cannot_invite_as_owner(client, world):
    assert invite(client, world.owner, world.a, "o@x.test", "owner").status_code == 400


def test_invite_rejects_existing_member_and_duplicates(client, world):
    r = invite(client, world.owner, world.a, "AGENT@a.test", "viewer")
    assert r.status_code == 400 and r.json()["error"]["code"] == "already_member"
    assert invite(client, world.owner, world.a, "d@x.test").status_code == 201
    dup = invite(client, world.owner, world.a, "D@x.test")
    assert dup.status_code == 400 and dup.json()["error"]["code"] == "invitation_exists"


def test_pending_invitation_cap(client, world, monkeypatch):
    monkeypatch.setattr("apps.workspaces.services.MAX_PENDING_INVITATIONS", 2)
    assert invite(client, world.owner, world.a, "1@x.test").status_code == 201
    assert invite(client, world.owner, world.a, "2@x.test").status_code == 201
    r = invite(client, world.owner, world.a, "3@x.test")
    assert r.status_code == 400 and r.json()["error"]["code"] == "invitation_limit"


def test_accept_rejects_wrong_user_unverified_expired_revoked_garbage(client, world):
    from datetime import timedelta

    from django.utils import timezone

    from apps.core.tenancy import tenant_context
    from apps.workspaces.models import Invitation

    invite(client, world.owner, world.a, "target@x.test", "viewer")
    token = token_from_mail(mail.outbox[0])
    post = lambda u, t: as_user(client, u).post("/api/v1/invitations/accept/", {"token": t}, format="json")  # noqa: E731

    wrong = make_user("someone-else@x.test")
    r1, r2 = post(wrong, token), post(wrong, "not-a-real-token")
    assert r1.status_code == r2.status_code == 400
    assert r1.json()["error"]["details"] == r2.json()["error"]["details"]  # same answer: no oracle

    unverified = make_user("target@x.test", verified=False)
    assert post(unverified, token).status_code == 403

    target = make_user("target2@x.test")
    with tenant_context(world.a.pk):  # expire it
        Invitation.objects.for_workspace(world.a).filter(email="target@x.test").update(
            expires_at=timezone.now() - timedelta(seconds=1))
    assert post(target, token).status_code == 400

    invite(client, world.owner, world.a, "target2@x.test", "viewer")  # new pending, then revoke it
    token2 = token_from_mail(mail.outbox[-1])
    inv_id = next(i["id"] for i in as_user(client, world.owner).get(url(world.a, "invitations/")).json()
                  if i["email"] == "target2@x.test")
    assert as_user(client, world.owner).delete(url(world.a, f"invitations/{inv_id}/")).status_code == 204
    assert post(target, token2).status_code == 400
    again = as_user(client, world.owner).delete(url(world.a, f"invitations/{inv_id}/"))
    assert again.status_code == 400 and again.json()["error"]["code"] == "invitation_not_pending"


def test_admin_cannot_revoke_an_admin_invitation(client, world):
    invite(client, world.owner, world.a, "adm@x.test", "admin")
    inv_id = as_user(client, world.owner).get(url(world.a, "invitations/")).json()[0]["id"]
    assert as_user(client, world.admin).delete(url(world.a, f"invitations/{inv_id}/")).status_code == 403


def test_only_admins_see_invitations_and_audit_log(client, world):
    for who in (world.agent, world.viewer):
        assert as_user(client, who).get(url(world.a, "invitations/")).status_code == 403
        assert as_user(client, who).get(url(world.a, "audit-log/")).status_code == 403
    for who in (world.owner, world.admin):
        assert as_user(client, who).get(url(world.a, "audit-log/")).status_code == 200


# ---------------- audit ----------------
def test_audit_log_records_membership_lifecycle_and_paginates(client, world):
    invite(client, world.owner, world.a, "a1@x.test", "viewer")
    t = membership(world.a, world.agent)
    as_user(client, world.owner).patch(url(world.a, f"members/{t.pk}/"), {"role": "viewer"}, format="json")
    page = as_user(client, world.owner).get(url(world.a, "audit-log/") + "?limit=2").json()
    assert page["count"] >= 3 and len(page["results"]) == 2
    assert page["results"][0]["action"] == "member.role_changed"
    assert page["results"][0]["metadata"] == {"email": "agent@a.test", "from": "agent", "to": "viewer"}
    assert as_user(client, world.owner).get(url(world.a, "audit-log/") + "?limit=abc").status_code == 400
    assert len(as_user(client, world.owner).get(url(world.a, "audit-log/") + "?limit=9999").json()["results"]) <= 100


# ---------------- performance guard ----------------
def test_member_list_query_count_is_constant(client, world, django_assert_max_num_queries):
    from .conftest import add_member

    c = as_user(client, world.owner)
    with django_assert_max_num_queries(12):
        c.get(url(world.a, "members/"))
    for i in range(25):
        add_member(world.a, make_user(f"bulk{i}@x.test"), "viewer")
    with django_assert_max_num_queries(12):  # no N+1: same budget with 29 members
        r = c.get(url(world.a, "members/"))
    assert len(r.json()) == 29


def test_api_responses_are_not_cacheable(client, world):
    r = as_user(client, world.owner).get(url(world.a))
    assert r["Cache-Control"] == "no-store"
