from django.conf import settings
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower

from apps.accounts.models import User
from apps.core.models import BaseModel
from apps.core.tenancy import TenantModel


class Role(models.TextChoices):
    OWNER = "owner", "Owner"
    ADMIN = "admin", "Admin"
    AGENT = "agent", "Agent"
    VIEWER = "viewer", "Viewer"


class Workspace(BaseModel):
    """Tenant root. Visible only to its members (enforced by RLS)."""

    class DataRegion(models.TextChoices):
        EGYPT = "eg", "Egypt"

    name = models.CharField(max_length=120)
    industry = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=2, default="EG")
    timezone = models.CharField(max_length=64, default="Africa/Cairo")
    default_locale = models.CharField(max_length=2, choices=User.Locale.choices, default=User.Locale.AR)
    data_region = models.CharField(max_length=8, choices=DataRegion.choices, default=DataRegion.EGYPT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    def __str__(self):
        return self.name


class Membership(TenantModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=10, choices=Role.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["workspace", "user"], name="membership_unique_user_per_workspace"),
            # exactly one owner per workspace, enforced by the database
            models.UniqueConstraint(
                fields=["workspace"], condition=Q(role="owner"), name="membership_single_owner_per_workspace"
            ),
            models.CheckConstraint(condition=Q(role__in=[r.value for r in Role]), name="membership_valid_role"),
        ]
        indexes = [models.Index(fields=["user"], name="membership_user_idx")]


class Invitation(TenantModel):
    email = models.EmailField(max_length=254)
    role = models.CharField(max_length=10, choices=Role.choices)
    token_hash = models.CharField(max_length=64, unique=True)  # sha256 hex; the raw token is never stored
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    expires_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True, blank=True)
    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    revoked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("email"), "workspace",
                condition=Q(accepted_at__isnull=True, revoked_at__isnull=True),
                name="invitation_one_pending_per_email",
            ),
            models.CheckConstraint(condition=~Q(role="owner"), name="invitation_never_owner"),
        ]

    @property
    def is_pending(self):
        return self.accepted_at is None and self.revoked_at is None
