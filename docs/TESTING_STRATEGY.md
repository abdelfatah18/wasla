# Testing Strategy — WASLA

Rule: never claim a test passed unless it was executed successfully; reports quote actual results.

## Layers
| Layer | Tools (proposed) | Focus |
|---|---|---|
| Backend unit | pytest, pytest-django | Services, business rules, validators |
| Backend API | DRF test client | Contracts, permissions, error format |
| **Tenant isolation** | pytest (parametrized per resource) | A cannot see/modify B — mandatory for every tenant model/endpoint |
| Database | pytest-django | Constraints, migrations apply cleanly forward |
| Webhook/Integration | recorded fixtures + MockProvider | Signature verify, idempotency, duplicate events |
| Workflow engine | pytest + Celery eager/test worker | Retries, timeouts, idempotency, approval, failure recovery |
| AI | mock provider + schema tests | Output validation, fallback on invalid/low confidence |
| Frontend unit/component | Vitest, Testing Library | Components, forms, i18n |
| E2E | Playwright | Critical journeys in AR (RTL) and EN (LTR) |
| Accessibility | axe checks + manual | WCAG 2.1 AA on core flows |
| Performance | k6 or Locust (decide Sprint 11) | Inbox, webhook ingestion |

## CI (GitHub Actions, from Sprint 1)
Lint + type check + tests for backend and frontend on every PR; migration check (`makemigrations --check`); dependency audit. CI uses only synthetic data and MockProvider; no real credentials.

## Definition of done (per feature)
Code + tests for business rules + permission tests + tenant isolation tests (if tenant-owned) + docs updated + no failing tests.

## Test data
Factories (factory_boy) producing synthetic Arabic/English data. Never production data.
