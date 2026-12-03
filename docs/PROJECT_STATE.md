# PROJECT_STATE — WASLA (وصلة)

> Primary source of truth. Update at the end of every task. Last updated: 2026-11-07.

## Current phase
Phase 2 — Core platform (Sprint 2 delivered, awaiting owner review)

## Current Sprint
Sprint 2 (workspaces, team, tenant isolation) **delivered, awaiting owner review**. Next: Sprint 3.

## Current task
Owner review of Sprint 2 (security/performance assessments + UI in a real browser) and one run of `docker compose up` on the owner's machine.

## Completed tasks
- [x] Master prompt reviewed and product vision confirmed.
- [x] Research: WhatsApp pricing model, n8n licensing, Egypt payment gateways, Egypt PDPL / data residency, local hosting landscape (see `docs/sprints/sprint-00/RESEARCH_REPORT.md`).
- [x] PRD, personas, journeys, MVP scope, FR/NFR.
- [x] Architecture, database design (initial ERD), API strategy, security, testing, deployment, design direction.
- [x] ADR-0001 … ADR-0008 drafted.
- [x] Lean Budget plan.
- [x] Sitemap, backlog, acceptance criteria (Sprint 1–2 detailed), risks.

## Sprint 1a completed
- [x] Backend skeleton, settings split, PostgreSQL/Redis/Celery, health, error envelope, OpenAPI (validated).
- [x] Auth API (register/login/logout/me/password change+reset/email verify), 31 tests executed and passed.
- [x] Dockerfile, docker-compose.yml, CI workflow (written; compose/CI not executed).

## Sprint 1b completed
- [x] Frontend foundation, i18n AR/EN + RTL/LTR, tokens + core components (AA contrast tested), typed API client, auth UI. 60 frontend tests executed and passing; full-stack auth flow verified through the Vite proxy.
- [ ] Not verified: real browser rendering; docker compose; GitHub CI.

## Sprint 2 completed
- [x] Workspaces, memberships/roles, invitations, audit log (API + UI). Tenant isolation: workspace-in-URL, ORM guard, PostgreSQL RLS (FORCE) with restricted runtime role, startup guard, isolation test matrix.
- [x] Security risk assessment and performance assessment documents; ADR-0011, ADR-0012.
- [x] Backend 139 + frontend 87 tests executed and passing; live two-tenant run as the restricted DB role.
- [ ] Not verified: real browser, pen test, docker compose, GitHub CI, production infrastructure.

## Pending tasks
- [x] ADR-0009 approved by owner (2026-11-08).
- [ ] Owner review of design tokens/UI (ADR-0010).
- [x] Sprint 2 (delivered).
- [ ] Sprint 3.
- [ ] Owner approval of Sprint 0 (acceptance gate).
- [ ] Sprint 1 planning (starts only after approval).

## Blocked tasks
- None currently. External dependencies that will block later Sprints (not now): Meta Business verification (Sprint 3 live testing), legal advice on PDPL (before first real customer).

## Accepted decisions (approved by owner)
| # | Decision | Date |
|---|---|---|
| A1 | Initial target market: Egypt first, Gulf later | 2026-11-07 |
| A2 | Team: owner + AI assistant only, no large team | 2026-11-07 |
| A3 | No binding launch dates for customers for now | 2026-11-07 |
| A4 | **Lean Budget policy**: spend nothing until there is a concrete need; cheapest solution that meets the requirement; never trade security/isolation/testing for savings (ADR-0008) | 2026-11-07 |
| A5 | Development uses synthetic data only until a pilot is approved | 2026-11-07 |

## Proposed decisions (awaiting owner approval)
ADR-0001 Modular monolith · ADR-0002 Tenancy model · ADR-0003 Own workflow engine (not n8n Community) · ADR-0004 WhatsApp official Cloud API, customer-owned WABA ("Model A") · ADR-0005 AI Gateway · ADR-0006 Data residency (Egypt-hosted production, `data_region` field) · ADR-0007 Billing provider abstraction, gateway deferred to Sprint 10 · ADR-0009 Session-cookie auth (accepted) · ADR-0010 Frontend stack · ADR-0011 Tenant isolation (RLS) · ADR-0012 Workspace addressing & ownership.

## Open questions
1. Is the Model A (customer connects their own WABA) feasible without WASLA being a Meta Tech Provider/Solution Partner? Must be verified from Meta's official docs (Sprint 0 follow-up / Sprint 3).
2. Exact WhatsApp rates for Egypt and whether service replies became chargeable from 2026-10-01 (sources conflict). Verify on Meta's official rate card.
3. Legal: does WASLA need a PDPC license/permit as controller/processor, and when? Needs an Egyptian data-protection lawyer (once, at pilot time).
4. Auth mechanism: session cookie + CSRF proposed in ADR-0009 (awaiting approval).
5. Which local hosting provider for the pilot (compare price/terms in Sprint 0 follow-up; do not guess prices).
6. Brand assets (logo, final color values) — owner to supply or approve generated direction.

## Known bugs
None (no code).

## Technical debt
See `docs/TECH_DEBT.md` (currently only deferred decisions).

## Next actions
1. Owner reviews Sprint 0 report and approves or requests changes.
2. On approval: Sprint 1 planning (foundation: Docker, Django, React, CI, auth).
