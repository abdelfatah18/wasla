"""Role rules (docs/SECURITY.md matrix). Single place so views, services and tests agree."""
from .models import Role

OWNER, ADMIN, AGENT, VIEWER = Role.OWNER, Role.ADMIN, Role.AGENT, Role.VIEWER
ALL_ROLES = {OWNER, ADMIN, AGENT, VIEWER}
ADMINS = {OWNER, ADMIN}

# Roles that an actor may assign to / manage in others (never OWNER: ownership changes only by transfer).
MANAGEABLE_BY = {
    OWNER: {ADMIN, AGENT, VIEWER},
    ADMIN: {AGENT, VIEWER},
}


def can_manage(actor_role: str, target_role: str) -> bool:
    return target_role in MANAGEABLE_BY.get(actor_role, set())


def can_assign(actor_role: str, new_role: str) -> bool:
    return new_role in MANAGEABLE_BY.get(actor_role, set())
