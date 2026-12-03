# Deployment — WASLA

Status: Strategy only (Sprint 0). Operational detail is written in Sprint 11–12.

## Environments
| Env | Purpose | Data | Where |
|---|---|---|---|
| local | Development | Synthetic | Developer machine, Docker Compose |
| ci | Automated tests | Synthetic | GitHub Actions |
| staging (optional) | Pre-release checks | Synthetic | Cheapest option, only if needed |
| production-eg | Pilot/paying Egyptian customers | Real | Egypt-hosted infrastructure (ADR-0006) |

## Lean deployment target (pilot)
Single small server (VM or bare metal) in Egypt running Docker Compose: reverse proxy (TLS), Django/gunicorn, Celery worker + beat, PostgreSQL, Redis. No Kubernetes. Scale vertically first; split database/workers when metrics justify it.

## Requirements before first real customer
1. Hosting provider chosen after documented comparison (prices/terms verified, not guessed).
2. Backups: automated PostgreSQL backups **stored in Egypt** (a copy abroad would be a cross-border transfer), restore tested.
3. TLS, firewall, SSH hardening, secrets in environment/secret store.
4. Error monitoring and uptime check.
5. Legal confirmation (PDPL) — see SECURITY.md.
6. Runbook: deploy, rollback, migrate, restore.

## Configuration
Environment-based (`.env.example` in repo, no secrets). Pinned images and dependencies.

## Database roles (required — tenant isolation depends on it)
1. Create the runtime role once, before the first migration: `infrastructure/postgres/init-app-role.sql` (set a strong secret password; the file's value is for local development only).
2. Run `python manage.py migrate` with the **owner** credentials; run the app/worker/beat with the **`wasla_app`** credentials (`DATABASE_URL`). Compose does this via `MIGRATE_DATABASE_URL`.
3. Never point the application at a superuser. `config/wsgi.py` refuses to start in production if the role is a superuser or has BYPASSRLS.
4. Connection poolers must use session or transaction pooling (statement pooling breaks transaction-local settings).
