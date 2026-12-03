# Sprint 1a Report — Backend, Docker, Auth

## What was actually executed (real results)
| Check | Command (in `backend/`) | Result |
|---|---|---|
| Tests | `pytest -q` (PostgreSQL 16) | **31 passed** |
| Lint | `ruff check .` | All checks passed |
| Migrations | `python manage.py makemigrations --check --dry-run` | No changes detected |
| OpenAPI | `python manage.py spectacular --validate --fail-on-warn` | No warnings/errors |
| Dependency audit | `pip-audit -r requirements/base.txt` | Initially 5 DRF vulnerabilities in 3.16.1 → upgraded to 3.18.3 → **none found** |
| Prod config | `check --deploy` with production settings | Only HSTS subdomains/preload advisories left (intentional for now) |
| Celery | real worker + Redis, `ping.delay().get()` | returned `pong` |
| Server | gunicorn + `GET /api/v1/health/` | 200 `{"status":"ok",...}` |

## NOT executed (be aware)
- `docker compose up` and the Dockerfile build: no Docker in the build sandbox. YAML syntax was validated only. **Owner must run it once** (steps below).
- The GitHub Actions workflow was not run on GitHub.
- Frontend: not part of 1a.

## Run it yourself
From the repo root (`wasla/`):
1. `cp .env.example .env`
2. `docker compose up --build`
3. Open `http://localhost:8000/api/v1/health/` → should return `{"status":"ok",...}`
Tests without Docker, from `wasla/backend/` (needs a local PostgreSQL with user/db `wasla`): `python -m venv .venv && . .venv/bin/activate && pip install -r requirements/dev.txt && pytest -q`

## Decision needing approval
ADR-0009: session cookie + CSRF instead of JWT (rationale in the ADR). Easy to change now, costlier after Sprint 2.

## Security notes
Argon2; anti-enumeration on register/login/reset; single-use 24h tokens; sessions die on password change/reset; CSRF enforced (tested with a real enforcing client); throttling ignores spoofed `X-Forwarded-For`; error envelope hides internals.
