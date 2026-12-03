"""Workspace, membership and invitation use-cases. All writes are audited; the caller has already
set the workspace DB context (see views.WorkspaceView)."""
import hashlib
import secrets
import uuid
from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.audit import services as audit
from apps.core.tenancy import set_invite_hash, set_workspace_context

from . import permissions as perms
from .models import Invitation, Membership, Role, Workspace

INVITE_TTL = timedelta(days=7)
MAX_PENDING_INVITATIONS = 50


class ServiceError(Exception):
    """Business-rule violation: becomes an API error with a stable `code`."""

    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code, self.message, self.status = code, message, status


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


# ---------------- workspaces ----------------
@transaction.atomic
def create_workspace(*, user, data: dict, request=None) -> Workspace:
    if not user.is_email_verified:
        raise ServiceError("email_not_verified", "Verify your email first.", 403)
    ws_id = uuid.uuid4()
    set_workspace_context(ws_id)  # RLS: the creator becomes owner inside this workspace's scope
    ws = Workspace.objects.create(id=ws_id, created_by=user, **data)
    Membership.objects.create(workspace=ws, user=user, role=Role.OWNER)
    audit.record(workspace_id=ws.pk, actor=user, action="workspace.created", target_type="workspace",
                 target_id=ws.pk, request=request)
    return ws


@transaction.atomic
def update_workspace(*, ws: Workspace, actor, data: dict, request=None) -> Workspace:
    changed = {k: v for k, v in data.items() if getattr(ws, k) != v}
    for k, v in changed.items():
        setattr(ws, k, v)
    if changed:
        ws.save(update_fields=[*changed, "updated_at"])
        audit.record(workspace_id=ws.pk, actor=actor, action="workspace.updated", target_type="workspace",
                     target_id=ws.pk, metadata={"fields": sorted(changed)}, request=request)
    return ws


# ---------------- members ----------------
def _lock_member(ws, member_id) -> Membership:
    try:
        return Membership.objects.for_workspace(ws).select_related("user").select_for_update().get(pk=member_id)
    except Membership.DoesNotExist:
        raise ServiceError("not_found", "Not found.", 404) from None


@transaction.atomic
def change_role(*, ws, actor: Membership, member_id, new_role: str, request=None) -> Membership:
    target = _lock_member(ws, member_id)
    if target.pk == actor.pk:
        raise ServiceError("cannot_change_own_role", "You cannot change your own role.")
    if target.role == Role.OWNER:
        raise ServiceError("owner_protected", "Transfer ownership instead of changing the owner's role.", 403)
    if not (perms.can_manage(actor.role, target.role) and perms.can_assign(actor.role, new_role)):
        raise ServiceError("permission_denied", "You don't have permission to do that.", 403)
    old = target.role
    target.role = new_role
    target.save(update_fields=["role", "updated_at"])
    audit.record(workspace_id=ws.pk, actor=actor.user, action="member.role_changed", target_type="membership",
                 target_id=target.pk, metadata={"email": target.user.email, "from": old, "to": new_role},
                 request=request)
    return target


@transaction.atomic
def remove_member(*, ws, actor: Membership, member_id, request=None) -> None:
    target = _lock_member(ws, member_id)
    leaving = target.pk == actor.pk
    if target.role == Role.OWNER:
        raise ServiceError("owner_protected", "The owner can't be removed; transfer ownership first.", 403)
    if not leaving and not perms.can_manage(actor.role, target.role):
        raise ServiceError("permission_denied", "You don't have permission to do that.", 403)
    email, role, pk = target.user.email, target.role, target.pk
    target.delete()
    audit.record(workspace_id=ws.pk, actor=actor.user, action="member.left" if leaving else "member.removed",
                 target_type="membership", target_id=pk, metadata={"email": email, "role": role}, request=request)


@transaction.atomic
def transfer_ownership(*, ws, actor: Membership, member_id, request=None) -> None:
    if actor.role != Role.OWNER:
        raise ServiceError("permission_denied", "Only the owner can transfer ownership.", 403)
    owner = _lock_member(ws, actor.pk)
    target = _lock_member(ws, member_id)
    if target.pk == owner.pk or target.role != Role.ADMIN:
        raise ServiceError("invalid_transfer_target", "Ownership can only be transferred to an admin.")
    owner.role = Role.ADMIN  # demote first: the DB allows only one owner at a time
    owner.save(update_fields=["role", "updated_at"])
    target.role = Role.OWNER
    target.save(update_fields=["role", "updated_at"])
    audit.record(workspace_id=ws.pk, actor=actor.user, action="ownership.transferred", target_type="membership",
                 target_id=target.pk, metadata={"to": target.user.email}, request=request)


# ---------------- invitations ----------------
def _invite_email(inv: Invitation, ws: Workspace, token: str) -> None:
    link = f"{settings.FRONTEND_URL}/accept-invite?token={token}"
    if ws.default_locale == "ar":
        subject = f"دعوة للانضمام إلى {ws.name} على وصلة"
        body = (f"تمت دعوتك للانضمام إلى «{ws.name}» بدور {inv.role}.\n"
                f"افتح الرابط بعد تسجيل الدخول بنفس هذا البريد:\n{link}\n\nالرابط صالح 7 أيام.")
    else:
        subject = f"You're invited to {ws.name} on WASLA"
        body = (f"You've been invited to join “{ws.name}” as {inv.role}.\n"
                f"Open the link after signing in with this email address:\n{link}\n\nThe link is valid for 7 days.")
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [inv.email], fail_silently=False)


@transaction.atomic
def create_invitation(*, ws: Workspace, actor: Membership, email: str, role: str, request=None) -> Invitation:
    if not perms.can_assign(actor.role, role):
        raise ServiceError("permission_denied", "You can't invite someone with that role.", 403)
    if Membership.objects.for_workspace(ws).filter(user__email__iexact=email).exists():
        raise ServiceError("already_member", "This person is already a member.")
    pending = Invitation.objects.for_workspace(ws).filter(accepted_at__isnull=True, revoked_at__isnull=True)
    if pending.count() >= MAX_PENDING_INVITATIONS:
        raise ServiceError("invitation_limit", "Too many pending invitations. Revoke some first.")
    token = secrets.token_urlsafe(32)
    try:
        with transaction.atomic():
            inv = Invitation.objects.create(
                workspace=ws, email=email, role=role, token_hash=_hash(token), invited_by=actor.user,
                expires_at=timezone.now() + INVITE_TTL)
    except IntegrityError:
        raise ServiceError("invitation_exists", "A pending invitation already exists for this email.") from None
    audit.record(workspace_id=ws.pk, actor=actor.user, action="invitation.created", target_type="invitation",
                 target_id=inv.pk, metadata={"email": email, "role": role}, request=request)
    _invite_email(inv, ws, token)
    return inv


@transaction.atomic
def revoke_invitation(*, ws, actor: Membership, invitation_id, request=None) -> None:
    try:
        inv = Invitation.objects.for_workspace(ws).select_for_update().get(pk=invitation_id)
    except Invitation.DoesNotExist:
        raise ServiceError("not_found", "Not found.", 404) from None
    if not perms.can_manage(actor.role, inv.role):
        raise ServiceError("permission_denied", "You don't have permission to do that.", 403)
    if not inv.is_pending:
        raise ServiceError("invitation_not_pending", "This invitation is no longer pending.")
    inv.revoked_at = timezone.now()
    inv.save(update_fields=["revoked_at"])
    audit.record(workspace_id=ws.pk, actor=actor.user, action="invitation.revoked", target_type="invitation",
                 target_id=inv.pk, metadata={"email": inv.email}, request=request)


def _invalid_invitation() -> ServiceError:
    return ServiceError("invalid_invitation", "This invitation is invalid or has expired.")


@transaction.atomic
def accept_invitation(*, user, token: str, request=None) -> Membership:
    """Every failure reason returns the same error: no oracle for token state or invited address."""
    if not user.is_email_verified:
        raise ServiceError("email_not_verified", "Verify your email first.", 403)
    set_invite_hash(_hash(token))  # RLS exposes exactly the row whose token hash matches
    # No select_related("workspace"): the invitee isn't a member yet, so RLS hides that row (and a JOIN would
    # silently drop the invitation). Only the invitation row itself is exposed by the token hash.
    inv = Invitation.objects.unscoped().select_for_update().filter(token_hash=_hash(token)).first()
    if (inv is None or not inv.is_pending or inv.expires_at <= timezone.now()
            or inv.email.lower() != user.email.lower()):
        raise _invalid_invitation()
    set_workspace_context(inv.workspace_id)
    if Membership.objects.for_workspace(inv.workspace_id).filter(user=user).exists():
        raise _invalid_invitation()
    member = Membership.objects.create(workspace_id=inv.workspace_id, user=user, role=inv.role)
    inv.accepted_at, inv.accepted_by = timezone.now(), user
    inv.save(update_fields=["accepted_at", "accepted_by"])
    audit.record(workspace_id=inv.workspace_id, actor=user, action="invitation.accepted", target_type="membership",
                 target_id=member.pk, metadata={"role": inv.role}, request=request)
    return member
