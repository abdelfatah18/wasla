import uuid

from django.db import models

from apps.core.tenancy import TenantManager


class AuditLog(models.Model):
    """Append-only (database trigger + RLS without UPDATE/DELETE policies)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey("workspaces.Workspace", on_delete=models.PROTECT, related_name="+")
    actor_id = models.UUIDField(null=True, blank=True)  # plain value: survives user deletion untouched
    actor_email = models.CharField(max_length=254, blank=True)
    action = models.CharField(max_length=64)
    target_type = models.CharField(max_length=32, blank=True)
    target_id = models.CharField(max_length=64, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantManager()

    class Meta:
        indexes = [models.Index(fields=["workspace", "-created_at"], name="audit_ws_created_idx")]

    def __str__(self):
        return f"{self.action} @ {self.created_at}"
