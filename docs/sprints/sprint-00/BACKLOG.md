# Sprint Backlog & Acceptance Criteria

## Sprint 0 — remaining follow-ups (non-blocking for approval)
- S0-T10 Collect quotes/terms from 2–3 Egypt-hosting providers (no guessing prices).
- S0-T11 Verify Meta docs: Tech Provider requirement, Egypt rate card, service-message pricing after 2026-10-01, test-number terms.
- S0-T12 Prepare questions for a data-protection lawyer.

## Sprint 1 — Project Foundation (detailed)
**Objective:** a running, tested skeleton the owner can start with one command.
| ID | Task | Acceptance criteria |
|---|---|---|
| S1-T1 | Repo init, structure, .gitignore, README | Matches ARCHITECTURE/repo layout; no secrets |
| S1-T2 | Backend setup (Django, DRF, settings split, pinned deps) | `manage.py check` passes; settings per environment |
| S1-T3 | Docker Compose (backend, frontend, PostgreSQL, Redis, Celery worker/beat) | `docker compose up` starts all services; health endpoint returns OK |
| S1-T4 | Frontend setup (Vite, React, TS, Tailwind, Router, TanStack Query, RHF+Zod) | `npm run dev/build/test` work; pinned lock file |
| S1-T5 | i18n + RTL/LTR foundation | Language switch works; layout flips correctly; Arabic font loaded locally |
| S1-T6 | Design-system base (tokens, core components) | Components documented; AA contrast checked |
| S1-T7 | Authentication (register, login/logout, reset, email verify with console email backend) | API + UI working; throttling; tests pass |
| S1-T8 | OpenAPI schema + generated TS types | Schema served; frontend uses typed client |
| S1-T9 | CI pipeline (lint, types, tests, migration check) | Green on PR |
| S1-T10 | Initial tests | Auth + health tests executed and reported with real results |
| S1-T11 | Docs & packaging | PROJECT_STATE, CHANGELOG, Sprint report, 3 ZIPs verified |
**Out of scope:** workspaces, WhatsApp, any business module.

## Sprint 2 — Workspaces & Team (detailed)
| ID | Task | Acceptance criteria |
|---|---|---|
| S2-T1 | Workspace + business profile | Create/edit; `data_region` set |
| S2-T2 | Memberships & roles | Matrix in SECURITY.md enforced server-side |
| S2-T3 | Invitations | Token expiry, accept flow, revoke |
| S2-T4 | Onboarding flow | New user reaches usable workspace without help |
| S2-T5 | Tenant scoping infrastructure | Scoped managers; no unscoped access on tenant models |
| S2-T6 | **Tenant isolation test suite** | Cross-workspace read/write/list denied for every resource; tests executed |
| S2-T7 | Audit log (basic) | Member/role changes recorded |
| S2-T8 | RLS evaluation | Written decision (adopt/defer) |

## Sprints 3–12
Task breakdown created at each Sprint's planning step per the protocol (objective, scope, out-of-scope, tasks, files, acceptance, risks), after the previous Sprint is approved.
