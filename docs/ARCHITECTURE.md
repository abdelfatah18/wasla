# Architecture — WASLA

Status: Proposed (Sprint 0). See `docs/DECISIONS/` for the rationale behind each choice.

## 1. Style
Modular monolith: one Django project, one deployable backend, one SPA frontend. No microservices (ADR-0001). Background work in Celery workers using the same codebase.

## 2. System context
```
Browser (React SPA, AR/EN, RTL/LTR)
        │ HTTPS  /api/v1
        ▼
Reverse proxy (TLS) ──► Django + DRF (gunicorn)
                           │
        ┌──────────────────┼────────────────────┐
        ▼                  ▼                    ▼
   PostgreSQL            Redis             Celery workers (+ beat)
 (all tenant data)  (cache, broker,     (webhook processing, workflow
                     rate limiting)      execution, AI calls, reminders)
                                              │
              ┌───────────────────────────────┼────────────────────┐
              ▼                               ▼                    ▼
   Integration layer                      AI Gateway          Billing provider
 (WhatsApp, Sheets, Email,                (providers,           abstraction
  future providers)                       prompts, validation)  (gateway TBD)
```
External inbound: Meta WhatsApp webhooks → `/api/v1/webhooks/whatsapp/` (signature-verified, stored raw, deduplicated, processed async).

## 3. Backend domains (modules, not necessarily separate Django apps)
`accounts`, `workspaces` (incl. memberships/roles), `integrations`, `messaging`, `customers`, `orders`, `tasks`, `workflows`, `workflow_engine`, `ai_engine`, `notifications`, `analytics`, `subscriptions`, `audit`, plus a `core` package (tenancy, permissions, base models, logging, errors).

Rules:
- Domains start as modules inside few Django apps; split only when justified.
- Dependency direction: `core` ← domains; higher-level domains (`workflow_engine`, `analytics`) may depend on lower ones, never the reverse. No circular imports. Cross-domain calls go through service functions, not model internals.
- Views are thin; business logic lives in `services/` (use-cases); serializers validate input.

## 4. Multi-tenancy (ADR-0002)
- Single database; every tenant-owned table has `workspace_id` (NOT NULL, indexed, FK).
- All tenant queries go through a workspace-scoped manager/queryset requiring a workspace argument; there is no unscoped default manager on tenant models.
- Workspace is resolved from the authenticated membership, never trusted from client-supplied IDs alone.
- Defense in depth to evaluate in Sprint 2: PostgreSQL Row-Level Security.
- Mandatory automated tests: for every tenant resource, user of workspace A cannot read/modify/list workspace B objects.

## 5. AuthN / AuthZ
- Roles per workspace membership: Owner, Admin, Agent, Viewer (permission matrix in SECURITY.md).
- Permission checks in DRF permission classes + service layer; frontend checks are UX only.
- Auth mechanism (session cookie vs JWT) decided in Sprint 1.

## 6. WhatsApp integration (ADR-0004)
- Official WhatsApp Business Platform / Cloud API only.
- `MessagingProvider` interface: `send_message`, `parse_webhook`, `verify_webhook`, `get_status`. Implementations: `WhatsAppCloudProvider`, `MockProvider` (default in dev/CI).
- Webhook pipeline: verify signature → persist raw event with provider event id (unique) → 200 quickly → Celery task normalizes → creates/updates Customer, Conversation, Message → emits domain event.
- Idempotency: unique constraint on `(provider, provider_message_id)` / event id.
- Credentials stored encrypted; never returned by APIs.

## 7. Workflow engine (ADR-0003)
Own engine, deliberately small: **Trigger → Conditions → Actions (sequential, with optional approval step)**.
- Definitions are versioned JSON validated by a schema; states: draft/published.
- Execution record per run with step records (status, input/output refs, timings, error). Statuses: queued, running, waiting_approval, succeeded, failed, cancelled, timed_out.
- Celery executes steps; each step has timeout and retry policy (exponential backoff, max attempts). Idempotency key per (workflow_version, trigger_event, step).
- Failed runs are visible in UI and surfaced in the dashboard and notifications.
- n8n Community is **not** embedded (license; see research report).

## 8. AI Gateway (ADR-0005)
Layers: `providers/` (vendor adapters) · `prompts/` (versioned) · `schemas/` (Pydantic output schemas) · `orchestrator` (task → prompt → provider → validate → fallback) · `usage` (tokens/cost per workspace) · `errors`.
- Every AI task returns a validated structured result with confidence; below threshold or invalid → safe fallback (no action, ask human).
- AI never executes sensitive actions; it proposes, a human or an explicit policy authorizes.
- PII minimization before sending text to external providers (PDPL cross-border implications).
- Default provider in dev/CI: mock/recorded responses (zero cost).

## 9. Integrations framework
`IntegrationProvider` base: `connect`, `disconnect`, `health_check`, capability declaration (triggers/actions it supports), credential schema. Directory lists providers by capability. New providers implement the interface; no platform rewrite.

## 10. Billing (ADR-0007)
Internal model: Plan, PlanLimit, Subscription, UsageRecord, Invoice-like BillingEvent. `PaymentProvider` interface; gateway chosen in Sprint 10 after comparison. Limits enforced in services (executions, AI calls, integrations, seats).

## 11. Frontend
React + TypeScript + Vite + Tailwind; TanStack Query (server state); React Router; React Hook Form + Zod. Feature-based folders. i18n with ICU messages; logical CSS properties (start/end) for RTL/LTR; typed API client generated from OpenAPI.

## 12. Observability
Structured JSON logs with `request_id`, `workspace_id`, `user_id`; error monitoring (tool chosen in Sprint 11 under Lean Budget); execution logs stored in DB for UI.

## 13. Environments & data residency (ADR-0006)
`local` (Docker Compose, synthetic data) · `ci` (GitHub Actions) · `staging` (optional, synthetic data) · `production-eg` (Egypt-hosted, real Egyptian customer data). `workspace.data_region` field exists from day one.
