"""Tenant isolation infrastructure.

Layers (defence in depth, see ADR-0011):
 1. Workspace id is part of every tenant URL; membership is verified on every request (404 otherwise).
 2. `TenantManager` refuses unscoped queries (`Model.objects.all()` raises).
 3. PostgreSQL Row-Level Security (FORCE) on every tenant table, driven by transaction-local settings
    set here. No context => no rows (fail closed).
 4. Mandatory cross-tenant isolation tests for every endpoint.
"""
from __future__ import annotations

import uuid
from contextlib import contextmanager

from django.db import DatabaseError, connection, models, transaction
from rest_framework.views import APIView

APP_USER = "app.user_id"
APP_WORKSPACE = "app.workspace_id"
APP_INVITE_HASH = "app.invite_hash"


class UnscopedQueryError(RuntimeError):
    """Raised when a tenant model is queried without a workspace scope."""


def _set(name: str, value) -> None:
    with connection.cursor() as cur:
        # is_local=true: value lives only until the end of the current transaction
        cur.execute("SELECT set_config(%s, %s, true)", [name, "" if value is None else str(value)])


def set_user_context(user_id) -> None:
    _set(APP_USER, user_id)


def set_workspace_context(workspace_id) -> None:
    _set(APP_WORKSPACE, workspace_id)


def set_invite_hash(token_hash: str | None) -> None:
    _set(APP_INVITE_HASH, token_hash)


def clear_context() -> None:
    for name in (APP_USER, APP_WORKSPACE, APP_INVITE_HASH):
        _set(name, None)


@contextmanager
def tenant_context(workspace_id, user_id=None):
    """For Celery tasks / scripts: run a block inside a transaction scoped to one workspace."""
    with transaction.atomic():
        set_workspace_context(workspace_id)
        if user_id is not None:
            set_user_context(user_id)
        try:
            yield
        finally:
            clear_context()


class TenantManager(models.Manager):
    """Default manager of tenant models: every query must name its scope explicitly."""

    def get_queryset(self):
        raise UnscopedQueryError(
            f"{self.model.__name__}.objects cannot be used directly; use .for_workspace(ws) "
            "(or .for_user(user) / .unscoped() with a documented reason)."
        )

    def _qs(self):
        return super().get_queryset()

    def for_workspace(self, workspace):
        return self._qs().filter(workspace_id=getattr(workspace, "pk", workspace))

    def for_user(self, user):
        return self._qs().filter(user_id=getattr(user, "pk", user))

    def unscoped(self):
        """Explicit escape hatch (grep-able; allow-listed by a test). RLS still applies at the database."""
        return self._qs()

    def create(self, **kwargs):
        if "workspace" not in kwargs and "workspace_id" not in kwargs:
            raise UnscopedQueryError("create() on a tenant model requires workspace=")
        return self._qs().create(**kwargs)


class TenantModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey("workspaces.Workspace", on_delete=models.PROTECT, related_name="+")

    objects = TenantManager()

    class Meta:
        abstract = True


class TenantAPIView(APIView):
    """Base for views touching tenant tables: sets the DB user context after authentication and
    always clears the tenant context when the request ends."""

    def perform_authentication(self, request):
        super().perform_authentication(request)
        if request.user and request.user.is_authenticated:
            set_user_context(request.user.pk)

    def dispatch(self, request, *args, **kwargs):
        try:
            return super().dispatch(request, *args, **kwargs)
        finally:
            try:
                clear_context()
            except DatabaseError:  # transaction already aborted; Django rolls it back anyway
                pass
