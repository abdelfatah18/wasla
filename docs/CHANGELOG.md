# Changelog

## [Unreleased]
### Sprint 2 — 2026-11-28
- Workspaces, memberships (Owner/Admin/Agent/Viewer), invitations, append-only audit log: API + UI (onboarding, workspace switcher, members & invitations, settings, activity log, accept-invite). Lazy-loaded routes.
- **Tenant isolation foundation:** workspace-in-URL, `TenantManager`, PostgreSQL RLS (FORCE) with a restricted runtime role, fail-closed context, startup guard against superuser/BYPASSRLS roles, isolation test matrix with coverage enforcement.
- Performance: persistent DB connections (API p50 down 2–6×); no-store caching headers on the API.
- Security/performance assessments added. ADR-0011 (isolation) and ADR-0012 (addressing & ownership).
- Tests: backend 139, frontend 87 (executed).

### Sprint 1b — 2026-11-08
- Frontend: React 19 + TS + Vite + Tailwind 4, router, TanStack Query, RHF+Zod, react-intl (AR default, RTL/LTR switch), self-hosted fonts, typed API client generated from OpenAPI, tokens + core components with automated AA contrast check and RTL guard.
- Auth UI: login, register, forgot/reset password, email verification, protected dashboard shell with logout and resend-verification.
- Backend: `Accept-Language` support (localised validation messages); password-policy errors now attached to their field (`password`/`new_password`).
- Docker Compose gains `frontend`; CI gains frontend job + OpenAPI/type sync checks. ADR-0009 accepted; ADR-0010 added.

### Sprint 1a — 2026-11-07
- Backend foundation: Django 5.2 + DRF, split settings, PostgreSQL, Redis, Celery, JSON logging with request id, uniform error envelope, health endpoint, OpenAPI schema.
- Auth: register, login/logout, me, password change/reset, email verification (session cookie + CSRF, Argon2, throttling, anti-enumeration). ADR-0009 proposed.
- Docker Compose (db, redis, backend, worker, beat), Dockerfile, CI workflow (backend), `.env.example`.
- 31 backend tests (executed), ruff clean, pip-audit clean (DRF upgraded to 3.18.3).

### Sprint 0 — 2026-11-07
- Added product, architecture, security, testing, deployment and design documentation (no application code).
- Added ADR-0001 … ADR-0008 (proposed).
- Added research report, lean budget plan, sitemap, backlog, risk register.
