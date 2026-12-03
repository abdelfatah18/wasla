# ADR-0012: Workspace addressing in the URL; ownership and role rules
- **Status:** Accepted (delegated by the owner, 2026-11-28)
- **Addressing:** workspace id is a path segment (`/api/v1/workspaces/{id}/...`, UI `/w/:id/...`). No hidden "current workspace" in the session: each request names its tenant, two tabs can work in two workspaces, and the membership check lives in one place (`WorkspaceView.initial`).
- **Roles** (server-enforced, mirrored in the UI): Owner > Admin > Agent > Viewer. Exactly **one Owner** per workspace, enforced by a partial unique index. Owner manages everyone; Admin manages Agents and Viewers only (cannot create or change Admins); Agents/Viewers are read-only on team data. Ownership changes only by explicit transfer to an Admin (`POST .../ownership/transfer/`); the owner cannot leave or be removed; nobody changes their own role.
- **Invitations:** random 256-bit token, only its SHA-256 is stored, 7-day expiry, single use, bound to a *verified* account with the *same email*; all failures return the same `invalid_invitation`. Max 50 pending per workspace; creation throttled.
- **Audit:** every membership/role/invitation/profile change is written to an append-only log (RLS without UPDATE/DELETE policies + trigger + revoked privileges).
- **Deferred:** deleting a workspace (needs a PDPL-compliant erasure design, Sprint 11).
