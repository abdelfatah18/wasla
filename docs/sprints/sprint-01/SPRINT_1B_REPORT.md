# Sprint 1b Report — Frontend foundation

## What was actually executed (real results)
| Check | Command | Result |
|---|---|---|
| Backend tests | `pytest -q` in `backend/` (PostgreSQL 16) | **32 passed** (31 + Accept-Language test) |
| Backend lint | `ruff check .` | All checks passed |
| Frontend tests | `npm test` in `frontend/` | **60 passed** (auth flows, i18n/RTL, API client/CSRF, 17+ contrast pairs, RTL class guard over every `.tsx`) |
| Typecheck | `npm run typecheck` | clean |
| Production build | `npm run build` | OK (JS ~489 kB / ~150 kB gzip; fonts bundled locally) |
| npm audit | `npm audit` | 0 vulnerabilities |
| OpenAPI sync | regenerate schema + types and diff | identical to committed `openapi.yaml` / `schema.d.ts` |
| **Full-stack run** | Django (`runserver`) + Vite dev proxy, driven with `curl` through `:5173` | CSRF cookie, register (weak pw → Arabic errors, 400), register (202), login without CSRF header → **403 csrf_failed**, login 200, `me` 200, verify-email link (single use; reuse → 400), logout 204, `me` after logout 401 |

Issues found by these checks and fixed this sprint: input-border contrast was 2.56:1 (needs 3:1) → token changed; backend put password-policy errors under `non_field_errors` instead of the field → fixed; `openapi-typescript` needs TypeScript 5 (7 breaks it) → pinned 5.9.3.

## NOT executed
- **No real browser** (no headless browser available): nothing was screenshot-checked, so visual quality of RTL layouts, spacing and fonts is **unverified by eye**. Please open it and tell me what looks off.
- `docker compose up` (no Docker in the sandbox) and GitHub Actions — config validated syntactically only.

## Run it yourself
From `wasla/`: `cp .env.example .env && docker compose up --build`, then open `http://localhost:5173` (frontend) — API health at `http://localhost:8000/api/v1/health/`. Emails print in the backend log: `docker compose logs -f backend`.
Without Docker: backend as in `SPRINT_1A_REPORT.md`; frontend from `wasla/frontend/`: `npm ci && npm run dev` (Django must run on :8000).
Tests: `cd wasla/frontend && npm test`.

## Decisions for the owner (reversible)
ADR-0010 stack/fonts; design tokens (navy/blue/teal, final values in `DESIGN_SYSTEM.md`) — no brand assets exist yet, so these are proposals.
