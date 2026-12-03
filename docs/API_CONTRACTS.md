# API Contracts & Strategy — WASLA

Status: Strategy (Sprint 0). Concrete endpoint contracts are added per Sprint and must be kept in sync with the generated OpenAPI schema.

## Principles
- REST, JSON, base path `/api/v1/`. Breaking changes require `/api/v2/`.
- OpenAPI 3 generated from DRF (drf-spectacular or equivalent, chosen in Sprint 1); frontend types generated from it.
- Workspace scoping: workspace is part of the path for tenant resources: `/api/v1/workspaces/{workspace_id}/conversations/`. Server verifies membership and role on every request.
- Auth: mechanism decided Sprint 1 (open question 4).
- Pagination: cursor-based for message/conversation lists; page-based acceptable for small admin lists. Response envelope: `{ "results": [...], "next": "...", "previous": "..." }`.
- Filtering/search via query parameters; allowed fields whitelisted.
- Idempotency: `Idempotency-Key` header supported on create endpoints with side effects (e.g. send message, create order).
- Rate limiting: per-user and per-IP throttles; stricter on auth and webhook-adjacent endpoints.
- Versioned webhooks: `/api/v1/webhooks/{provider}/`.

## Error format (all errors)
```json
{
  "error": {
    "code": "permission_denied",
    "message": "Human-readable English message",
    "details": { "field": ["..."] },
    "request_id": "uuid"
  }
}
```
Messages are translated on the client using `code`; the server never leaks internals or secrets. 404 (not 403) is returned for resources in another workspace to avoid existence leaks.

## Status codes
200/201/204 success · 400 validation · 401 unauthenticated · 403 forbidden (same workspace, insufficient role) · 404 not found/other tenant · 409 conflict/idempotency · 429 throttled · 5xx never contains stack traces.

## Planned resource groups (by Sprint)
S1 auth/profile · S2 workspaces, memberships, invitations · S3 integrations, webhooks, messages · S4 conversations, customers, notes · S5 orders, tasks, notifications · S6 ai (suggestions, summaries, usage) · S7 workflows, templates · S8 executions, approvals · S9 integration directory/connections · S10 dashboard, usage, plans, subscription.

## Compatibility rules
Additive changes only inside a version; never remove or rename fields without a deprecation period and approval; contract tests protect existing behavior.

## Sprint 1 — Auth & health (implemented; OpenAPI at `GET /api/v1/schema/`)
Auth = session cookie + CSRF (ADR-0009). Call `GET /auth/csrf/` first; send `X-CSRFToken` on every POST/PATCH.
| Method & path | Auth | Success | Notes |
|---|---|---|---|
| GET `/health/` | none | 200 `{status, checks}` / 503 | DB + cache check, no internals |
| GET `/auth/csrf/` | none | 200 `{csrf_token}` | sets CSRF cookie |
| POST `/auth/register/` | none | 202 (empty) | same response if email exists (anti-enumeration); verification email sent |
| POST `/auth/login/` | none | 200 user | 401 `invalid_credentials` (same for unknown email) |
| POST `/auth/logout/` | session | 204 | |
| GET/PATCH `/auth/me/` | session | 200 user | PATCH: `name`, `locale` (`ar`/`en`) only |
| POST `/auth/password/change/` | session | 204 | keeps current session |
| POST `/auth/password/reset/` | none | 204 | always 204 |
| POST `/auth/password/reset/confirm/` | none | 204 | `uid`, `token`, `new_password`; single-use, 24h |
| POST `/auth/email/verify/request/` | session | 204 | |
| POST `/auth/email/verify/confirm/` | none | 204 | `uid`, `token`; single-use |
Throttles (per IP, `NUM_PROXIES=0` ignores `X-Forwarded-For`): login 10/min, register 10/h, reset 5/h, verify-request 5/h, confirm 20/h, password-change 10/h. Error codes added: `invalid_credentials`, `csrf_failed`, `invalid_token`, `throttled`, `not_authenticated`.

## Sprint 2 — Workspaces, members, invitations, audit (implemented; OpenAPI at `GET /api/v1/schema/`)
Tenant endpoints live under `/api/v1/workspaces/{workspace_id}/`. A non-member **and** a non-existent workspace both answer `404 not_found`.
| Method & path | Roles | Success | Notes |
|---|---|---|---|
| GET `/workspaces/` | any user | 200 `[Workspace]` | only workspaces I belong to, with `my_role` |
| POST `/workspaces/` | verified email | 201 | caller becomes the single Owner; throttle 10/h; `data_region` fixed (`eg`) |
| GET / PATCH `/workspaces/{id}/` | member / owner, admin | 200 | PATCH: name, industry, country, timezone (IANA), default_locale |
| GET `/workspaces/{id}/members/` | member | 200 | name + email + role only |
| PATCH `/workspaces/{id}/members/{mid}/` | owner (any non-owner), admin (agent/viewer) | 200 | body `{role}`; never `owner`; not yourself |
| DELETE `/workspaces/{id}/members/{mid}/` | as above; anyone may remove themselves (leave) except the owner | 204 | |
| POST `/workspaces/{id}/ownership/transfer/` | owner | 204 | body `{membership_id}` of an admin |
| GET / POST `/workspaces/{id}/invitations/` | owner, admin | 200 / 201 | admin may invite agent/viewer only; token is **emailed, never returned**; max 50 pending |
| DELETE `/workspaces/{id}/invitations/{iid}/` | owner, admin (for roles they manage) | 204 | |
| POST `/invitations/accept/` | verified user whose email equals the invited email | 200 `{workspace_id, role}` | body `{token}`; every failure → `400 invalid_invitation` |
| GET `/workspaces/{id}/audit-log/?limit&offset` | owner, admin | 200 `{count, results}` | `limit` ≤ 100 |
New error codes: `email_not_verified`, `owner_protected`, `cannot_change_own_role`, `invalid_transfer_target`, `already_member`, `invitation_exists`, `invitation_limit`, `invitation_not_pending`, `invalid_invitation`. All API responses carry `Cache-Control: no-store`.
