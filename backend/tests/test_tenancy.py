"""Infrastructure-level isolation: managers, Row-Level Security, append-only audit, context hygiene."""
import pathlib
import re

import pytest
from django.db import DatabaseError, IntegrityError, connection, transaction

from apps.audit.models import AuditLog
from apps.core.tenancy import (
    UnscopedQueryError,
    clear_context,
    set_user_context,
    set_workspace_context,
    tenant_context,
)
from apps.workspaces.models import Invitation, Membership

from .conftest import as_user, make_user, make_workspace

pytestmark = pytest.mark.django_db


def scalar(sql, params=()):
    with connection.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()[0]


def test_database_role_cannot_bypass_rls():
    """If the app/test DB role were a superuser or BYPASSRLS, every RLS test below would be meaningless."""
    assert scalar("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname = current_user") is False


def test_rls_enabled_and_forced_on_every_tenant_table():
    rows = {}
    with connection.cursor() as cur:
        cur.execute("SELECT relname, relrowsecurity, relforcerowsecurity FROM pg_class WHERE relname = ANY(%s)",
                    [["workspaces_workspace", "workspaces_membership", "workspaces_invitation", "audit_auditlog"]])
        rows = {r[0]: (r[1], r[2]) for r in cur.fetchall()}
    assert len(rows) == 4 and all(v == (True, True) for v in rows.values()), rows


def test_every_tenant_model_has_rls_coverage():
    """A new TenantModel without an RLS migration must fail CI."""
    from django.apps import apps

    from apps.core.tenancy import TenantModel

    tenant_tables = {m._meta.db_table for m in apps.get_models() if issubclass(m, TenantModel)}
    tenant_tables.add(AuditLog._meta.db_table)  # AuditLog uses TenantManager without the abstract base
    with connection.cursor() as cur:
        cur.execute("SELECT relname FROM pg_class WHERE relforcerowsecurity")
        protected = {r[0] for r in cur.fetchall()}
    assert tenant_tables <= protected, tenant_tables - protected


def test_manager_refuses_unscoped_access():
    with pytest.raises(UnscopedQueryError):
        list(Membership.objects.all())
    with pytest.raises(UnscopedQueryError):
        Membership.objects.filter(role="owner").count()
    with pytest.raises(UnscopedQueryError):
        Membership.objects.create(user=make_user("x@x.test"), role="viewer")
    with pytest.raises(UnscopedQueryError):
        list(AuditLog.objects.all())


def test_unscoped_escape_hatch_is_allow_listed():
    root = pathlib.Path(__file__).resolve().parent.parent / "apps"
    hits = [p.relative_to(root).as_posix() for p in root.rglob("*.py")
            if "migrations" not in p.parts and re.search(r"\.unscoped\(", p.read_text())]
    assert sorted(hits) == ["core/tenancy.py", "workspaces/services.py"], hits


def test_rls_fails_closed_without_context(world):
    clear_context()
    assert scalar("SELECT count(*) FROM workspaces_membership") == 0
    assert scalar("SELECT count(*) FROM workspaces_workspace") == 0
    assert scalar("SELECT count(*) FROM workspaces_invitation") == 0
    assert scalar("SELECT count(*) FROM audit_auditlog") == 0


def test_rls_scopes_rows_to_the_current_workspace(world):
    with tenant_context(world.a.pk):
        assert scalar("SELECT count(DISTINCT workspace_id) FROM workspaces_membership") == 1
        assert scalar("SELECT count(*) FROM workspaces_membership") == 4
        assert scalar("SELECT count(*) FROM workspaces_workspace") == 1
        assert scalar("SELECT count(*) FROM workspaces_membership WHERE workspace_id = %s", [world.b.pk]) == 0
    with tenant_context(world.b.pk):
        assert scalar("SELECT count(*) FROM workspaces_membership") == 1


def test_user_context_reveals_only_own_memberships_and_workspaces(world):
    set_user_context(world.admin.pk)
    assert scalar("SELECT count(*) FROM workspaces_membership") == 1
    assert scalar("SELECT count(*) FROM workspaces_workspace") == 1
    clear_context()
    set_user_context(world.outsider.pk)
    assert scalar("SELECT count(*) FROM workspaces_workspace") == 0


def test_rls_blocks_writing_into_another_workspace(world):
    with tenant_context(world.a.pk):
        with pytest.raises(DatabaseError), transaction.atomic():
            Membership.objects.create(workspace=world.b, user=world.outsider, role="viewer")
        with pytest.raises(DatabaseError), transaction.atomic():
            Invitation.objects.create(workspace=world.b, email="x@y.test", role="viewer", token_hash="h" * 64,
                                      invited_by=world.owner, expires_at="2099-01-01T00:00:00Z")


def test_rls_update_and_delete_cannot_touch_other_workspaces(world):
    with tenant_context(world.a.pk):
        with connection.cursor() as cur:
            cur.execute("UPDATE workspaces_membership SET role = 'viewer' WHERE workspace_id = %s", [world.b.pk])
            assert cur.rowcount == 0
            cur.execute("DELETE FROM workspaces_membership WHERE workspace_id = %s", [world.b.pk])
            assert cur.rowcount == 0
            cur.execute("UPDATE workspaces_workspace SET name = 'pwn' WHERE id = %s", [world.b.pk])
            assert cur.rowcount == 0
    with tenant_context(world.b.pk):
        assert scalar("SELECT name FROM workspaces_workspace") == "Workspace B"


def test_cannot_create_workspace_on_behalf_of_someone_else(world):
    set_user_context(world.outsider.pk)
    set_workspace_context("00000000-0000-0000-0000-0000000000aa")
    with pytest.raises(DatabaseError), transaction.atomic():
        scalar("INSERT INTO workspaces_workspace (id, created_at, updated_at, name, industry, country, timezone, "
               "default_locale, data_region, created_by_id) VALUES ('00000000-0000-0000-0000-0000000000aa', now(), "
               "now(), 'x', '', 'EG', 'UTC', 'ar', 'eg', %s) RETURNING 1", [world.owner.pk])


def test_database_enforces_single_owner_per_workspace(world):
    with tenant_context(world.a.pk):
        with pytest.raises(IntegrityError), transaction.atomic():
            Membership.objects.create(workspace=world.a, user=world.outsider, role="owner")


def test_audit_log_cannot_be_rewritten_rls_layer(world):
    """Layer 1: no UPDATE/DELETE policies exist, so RLS hides every row from those statements."""
    with tenant_context(world.a.pk):
        before = scalar("SELECT count(*) FROM audit_auditlog")
        assert before >= 1
        with connection.cursor() as cur:
            cur.execute("UPDATE audit_auditlog SET action = 'tampered'")
            assert cur.rowcount == 0
            cur.execute("DELETE FROM audit_auditlog")
            assert cur.rowcount == 0
        assert scalar("SELECT count(*) FROM audit_auditlog") == before
        assert scalar("SELECT count(*) FROM audit_auditlog WHERE action = 'tampered'") == 0


def test_audit_log_cannot_be_rewritten_trigger_layer(world):
    """Layer 2: even if RLS were disabled (e.g. a superuser session), the trigger blocks every mutation.
    The DDL below is rolled back with the test transaction."""
    with tenant_context(world.a.pk):
        with connection.cursor() as cur:
            cur.execute("SET CONSTRAINTS ALL IMMEDIATE")  # flush deferred FK checks so ALTER is allowed
            cur.execute("ALTER TABLE audit_auditlog NO FORCE ROW LEVEL SECURITY")
            cur.execute("ALTER TABLE audit_auditlog DISABLE ROW LEVEL SECURITY")
        for sql in ("UPDATE audit_auditlog SET action = 'x'", "DELETE FROM audit_auditlog", "TRUNCATE audit_auditlog"):
            with pytest.raises(DatabaseError, match="append-only"), transaction.atomic(), connection.cursor() as cur:
                cur.execute(sql)


def test_context_is_cleared_when_a_request_ends(client, world):
    as_user(client, world.owner).get(f"/api/v1/workspaces/{world.a.pk}/")
    assert scalar("SELECT coalesce(current_setting('app.workspace_id', true), '')") == ""
    assert scalar("SELECT coalesce(current_setting('app.user_id', true), '')") == ""


def test_workspace_creation_via_service_scopes_to_new_workspace():
    owner = make_user("solo@x.test")
    ws = make_workspace(owner)
    with tenant_context(ws.pk):
        assert scalar("SELECT count(*) FROM workspaces_membership") == 1


def test_context_never_leaks_between_requests_on_a_reused_connection(client, world):
    """Persistent connections (CONN_MAX_AGE) are reused by the next request, possibly for another tenant."""
    from rest_framework.test import APIClient

    as_user(client, world.owner).get(f"/api/v1/workspaces/{world.a.pk}/members/")
    other = as_user(APIClient(), world.b_owner)
    r = other.get(f"/api/v1/workspaces/{world.a.pk}/members/")  # B's owner right after A's owner, same connection
    assert r.status_code == 404
    assert [w["name"] for w in other.get("/api/v1/workspaces/").json()] == ["Workspace B"]
    assert scalar("SELECT coalesce(current_setting('app.workspace_id', true), '')") == ""


def test_startup_guard_accepts_the_restricted_role_and_rejects_bypass_roles():
    from unittest import mock

    from apps.core import checks

    assert checks.rls_bypass_reason() is None
    checks.assert_rls_enforceable()  # no exception
    for row, text in (((True, False), "SUPERUSER"), ((False, True), "BYPASSRLS"), (None, "determine")):
        with mock.patch.object(checks, "connection") as conn:
            conn.cursor.return_value.__enter__.return_value.fetchone.return_value = row
            with pytest.raises(RuntimeError, match=text):
                checks.assert_rls_enforceable()
