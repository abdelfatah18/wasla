"""Fail-fast guard: Row-Level Security does not apply to superusers or BYPASSRLS roles."""
from django.db import connection


def rls_bypass_reason() -> str | None:
    """Return why the current DB role would bypass RLS, or None when it is safe."""
    with connection.cursor() as cur:
        cur.execute("SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user")
        row = cur.fetchone()
    if row is None:
        return "cannot determine the database role"
    if row[0]:
        return "the database role is a SUPERUSER"
    if row[1]:
        return "the database role has BYPASSRLS"
    return None


def assert_rls_enforceable() -> None:
    reason = rls_bypass_reason()
    if reason:
        raise RuntimeError(
            f"Refusing to start: {reason}, so tenant isolation (Row-Level Security) would be silently disabled. "
            "Connect the application as the restricted role (see infrastructure/postgres/init-app-role.sql)."
        )
