# Security — WASLA

Status: Baseline (Sprint 0). Reviewed and extended every Sprint; formal review in Sprint 11.

## Principles
Tenant isolation, least privilege, secrets never in code or frontend, validate all external input, auditability, defense in depth.

## Role permission matrix (initial)
| Capability | Owner | Admin | Agent | Viewer |
|---|:-:|:-:|:-:|:-:|
| Manage billing/subscription | ✔ | – | – | – |
| Delete workspace / transfer ownership | ✔ | – | – | – |
| Manage members & roles | ✔ | ✔ | – | – |
| Manage integrations/credentials | ✔ | ✔ | – | – |
| Create/publish workflows | ✔ | ✔ | – | – |
| View/reply to conversations, notes | ✔ | ✔ | ✔ | read-only |
| Create/edit customers, orders, tasks | ✔ | ✔ | ✔ | read-only |
| Approve workflow approval steps | ✔ | ✔ | per-step assignee | – |
| View audit log | ✔ | ✔ | – | – |
(Matrix to be confirmed in Sprint 2.)

## Controls
- **AuthN:** strong password hashing (Django defaults/argon2), email verification, password reset with expiring tokens, throttling on auth endpoints.
- **AuthZ:** server-side on every request; workspace scoping by membership.
- **Tenant isolation:** scoped managers, automated cross-tenant tests per resource, 404 on foreign resources, evaluate RLS.
- **Secrets:** environment variables for platform secrets; customer credentials encrypted at rest (envelope encryption with a master key from the environment/secret store); never logged, never returned by API.
- **Webhooks:** verify provider signatures, constant-time comparison, replay/duplicate protection, size limits.
- **Input/Output:** serializer validation; output encoding; file upload restrictions (type/size) when added.
- **Transport:** HTTPS everywhere, HSTS, secure cookies, CSRF protection (if session auth), CORS allow-list.
- **Dependencies:** pinned versions, lock files, automated vulnerability scanning in CI (tool chosen in Sprint 1 within free tiers).
- **Audit:** append-only log of administrative and security-relevant actions.
- **Data minimization:** store only what features need; retention rules documented before pilot.
- **AI:** PII minimization before external calls; prompts/outputs logged without secrets; human approval for sensitive actions; prompt-injection awareness (customer messages are untrusted input to the AI).

## Privacy & compliance (Egypt)
- PDPL Law 151/2020 and Executive Regulations 816/2025: see research report. Cross-border transfer (including cloud storage) requires a license/permit per the sources reviewed → ADR-0006.
- **Not legal advice.** A qualified Egyptian data-protection lawyer must confirm obligations before real customer data is processed.
- Breach response plan to be drafted before the pilot (Sprint 12).

## Incident handling (to be detailed in Sprint 11/12)
Detect → contain → assess → notify as required → remediate → post-mortem.

## Sprint 2 additions — tenant isolation (see ADR-0011 and `docs/sprints/sprint-02/SECURITY_RISK_ASSESSMENT.md`)
- **Database roles:** the application connects as `wasla_app` (no superuser, no BYPASSRLS, cannot alter schema, no UPDATE/DELETE/TRUNCATE on the audit table). Migrations run as the schema owner. Production start-up aborts if the role could bypass RLS.
- **Row-Level Security (FORCE)** on `workspaces_workspace`, `workspaces_membership`, `workspaces_invitation`, `audit_auditlog`; no context ⇒ no rows.
- **Roles confirmed** (matrix above, now implemented): single Owner; Admin manages Agents/Viewers; Agent/Viewer read-only for team data; ownership only by transfer.
- **Rules for developers:** new tenant table ⇒ `TenantModel` + RLS migration; new workspace endpoint ⇒ add to the isolation matrix; background tasks ⇒ `tenant_context()`; never `.unscoped()` without an ADR note.
