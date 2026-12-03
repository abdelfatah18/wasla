# Sprint 2 Report — Workspaces, team & tenant isolation

## Decisions made (owner delegated them: "security first, choose the best solution")
1. **RLS adopted** after measuring it (ADR-0011): four isolation layers, restricted DB role, fail-closed.
2. **Workspace in the URL; single Owner; Admin manages Agents/Viewers only** (ADR-0012). Workspace deletion deferred to Sprint 11 (needs a PDPL erasure design).

## What was actually executed (real results)
| Check | Result |
|---|---|
| Backend tests (`pytest -q`, PostgreSQL 16, non-superuser role) | **139 passed** |
| of which tenant isolation | endpoint matrix (10 endpoints × outsider / other-workspace member / anonymous + IDOR with foreign ids), SQL-level RLS tests, append-only audit (RLS layer and trigger layer), reused-connection leak test, startup-guard test, coverage tests that fail if a tenant table lacks RLS or an endpoint lacks matrix coverage |
| Frontend tests (`npm test`) | **87 passed** (auth flows, onboarding, workspace routing/switcher, role-based members UI, invitations, settings, audit, contrast AA, RTL class guard, i18n parity) |
| `ruff`, `makemigrations --check`, OpenAPI `--validate --fail-on-warn`, TS types in sync, `tsc`, `vite build` | all clean |
| `pip-audit`, `npm audit --omit=dev` | no known vulnerabilities |
| **Live run through HTTP**, server connected as the restricted role `wasla_app`, repeated 3× on persistent connections | cross-tenant requests: 404 on all endpoints both ways; wrong person's invitation token → 400, right person → 200; agent gets 403 on audit/invitations |
| DB-level proof as `wasla_app` without context | sees 0 rows in memberships/workspaces/audit; `UPDATE audit` → *permission denied*; `DROP TABLE` / `DISABLE ROW LEVEL SECURITY` → *must be owner* |
| Production boot as a real **superuser** | refuses to start (`RuntimeError`); as `wasla_app` starts |
| RLS benchmark 1M rows | no measurable overhead (0.28 ms p50 both ways) |
| API latency (1-vCPU sandbox) | p50 1.5–9.4 ms, p95 ≤ 14 ms single-request after enabling persistent connections (was 9–21 ms p50) |
| Frontend bundle | initial JS ≈ 154 kB gzip |

**Bugs found by these checks and fixed:** accepting an invitation silently failed because a `select_related("workspace")` JOIN was hidden by RLS (the invitee isn't a member yet) · business-rule errors lost their error code (UI couldn't translate them) · remove/revoke buttons had accessible names like "RemoveAgnes" · new DB connection per request wasted 8–12 ms · tests were slow because of Argon2 (tests now use a fast hasher, production Argon2 asserted separately).

## NOT executed
No real-browser check (RTL layout, fonts, Lighthouse), no penetration test, no `docker compose up`, no GitHub Actions run, no production-like infrastructure. Please open the UI in Arabic and English and tell me what looks wrong.

## Run it yourself
From `wasla/`: `cp .env.example .env && docker compose up --build` → frontend `http://localhost:5173`, API health `http://localhost:8000/api/v1/health/`; e-mails (verification, invitations) print in `docker compose logs -f backend`. Compose creates the restricted DB role automatically.
Backend tests without Docker (from `wasla/backend/`, needs PostgreSQL and a **non-superuser** DB role with CREATEDB): `python -m venv .venv && . .venv/bin/activate && pip install -r requirements/dev.txt && DATABASE_URL=postgres://USER:PASS@localhost:5432/wasla pytest -q`. Frontend: `cd wasla/frontend && npm ci && npm test`.

## Deliverables of the assessment you asked for
`SECURITY_RISK_ASSESSMENT.md` (16 risks, mitigation, evidence, residual) and `PERFORMANCE_ASSESSMENT.md` (targets, measurements, what wasn't measured). I did not benchmark competitors' products; targets use Google's "good" Web Vitals thresholds.
