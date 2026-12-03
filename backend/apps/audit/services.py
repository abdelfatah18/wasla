from rest_framework.throttling import BaseThrottle

from .models import AuditLog


def client_ip(request):
    return BaseThrottle().get_ident(request) if request is not None else None


def record(*, workspace_id, actor, action, target_type="", target_id="", metadata=None, request=None):
    """Write one audit entry. The workspace DB context must already be set (RLS)."""
    return AuditLog.objects.create(
        workspace_id=workspace_id,
        actor_id=getattr(actor, "pk", None),
        actor_email=getattr(actor, "email", ""),
        action=action,
        target_type=target_type,
        target_id=str(target_id),
        metadata=metadata or {},
        ip=client_ip(request),
    )
