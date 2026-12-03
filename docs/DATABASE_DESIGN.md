# Database Design — WASLA (initial ERD, Sprint 0)

Status: Proposed. PostgreSQL. Conventions: `id` UUID v4 primary keys (avoids enumeration); `created_at`/`updated_at` on all tables; `workspace_id` NOT NULL + indexed on every tenant-owned table; soft delete only where history matters; money as integer minor units + currency code.

```mermaid
erDiagram
  USER ||--o{ MEMBERSHIP : has
  WORKSPACE ||--o{ MEMBERSHIP : has
  WORKSPACE ||--o{ INVITATION : issues
  WORKSPACE ||--o{ INTEGRATION_CONNECTION : owns
  WORKSPACE ||--o{ CUSTOMER : owns
  CUSTOMER ||--o{ CONVERSATION : has
  CONVERSATION ||--o{ MESSAGE : contains
  CONVERSATION ||--o{ INTERNAL_NOTE : has
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--o{ ORDER_ITEM : contains
  WORKSPACE ||--o{ TASK : owns
  CUSTOMER ||--o{ TASK : "linked to"
  WORKSPACE ||--o{ WORKFLOW : owns
  WORKFLOW ||--o{ WORKFLOW_VERSION : versions
  WORKFLOW_VERSION ||--o{ WORKFLOW_EXECUTION : runs
  WORKFLOW_EXECUTION ||--o{ EXECUTION_STEP : steps
  WORKSPACE ||--o{ AI_USAGE_RECORD : tracks
  WORKSPACE ||--|| SUBSCRIPTION : has
  PLAN ||--o{ SUBSCRIPTION : defines
  WORKSPACE ||--o{ AUDIT_LOG : records
```

## Core tables (key columns only)
| Table | Key columns / constraints |
|---|---|
| `user` | email (unique, citext), password hash, name, locale, email_verified_at |
| `workspace` | name, business profile fields, timezone, default_locale, **data_region**, created_by |
| `membership` | user_id, workspace_id, role (owner/admin/agent/viewer); UNIQUE(user_id, workspace_id) |
| `invitation` | workspace_id, email, role, token_hash, expires_at, accepted_at |
| `integration_connection` | workspace_id, provider, status, encrypted_credentials, last_health_check_at, last_error |
| `webhook_event` | provider, provider_event_id, raw_payload, status, received_at, processed_at; **UNIQUE(provider, provider_event_id)** |
| `customer` | workspace_id, display_name, phone_e164, email, tags, notes; UNIQUE(workspace_id, phone_e164) where phone not null |
| `conversation` | workspace_id, customer_id, channel, status, assigned_to, last_message_at, last_inbound_at, last_outbound_at (for unanswered indicator) |
| `message` | workspace_id, conversation_id, direction, provider_message_id, body, media_ref, delivery_status, sent_at; **UNIQUE(workspace_id, provider, provider_message_id)** |
| `internal_note` | workspace_id, conversation_id, author_id, body |
| `order` | workspace_id, number (sequence per workspace), customer_id, conversation_id?, status, delivery_info, notes; UNIQUE(workspace_id, number) |
| `order_item` | order_id, description, quantity, unit_price_minor?, currency? (price nullable: never invented) |
| `task` | workspace_id, title, assignee_id, due_at, priority, status, customer_id?, conversation_id? |
| `notification` | workspace_id, user_id, type, payload, read_at |
| `workflow` / `workflow_version` | definition JSON (schema-validated), status draft/published, version number; one published version at a time |
| `workflow_execution` | workspace_id, workflow_version_id, trigger_event_ref, status, idempotency_key (UNIQUE), started_at, finished_at, error |
| `execution_step` | execution_id, step_key, status, attempt, input_ref, output_ref, error, timings |
| `ai_usage_record` | workspace_id, task_type, provider, model, tokens_in/out, cost_estimate, latency_ms, status |
| `plan`, `plan_limit`, `subscription`, `usage_record`, `billing_event` | provider-agnostic billing model |
| `audit_log` | workspace_id, actor_id, action, target_type/id, metadata, ip, created_at (append-only) |

## Indexing (initial, validate with real queries in Sprint 4/11)
- `conversation(workspace_id, status, last_message_at DESC)` for inbox.
- `conversation(workspace_id, assigned_to, status)`.
- `message(conversation_id, sent_at)`.
- `task(workspace_id, assignee_id, status, due_at)`.
- Trigram/GIN search index on customer name/phone (Sprint 4).

## Isolation
Composite integrity: child rows must reference a parent in the same workspace (enforced in services and tested; consider composite FKs `(workspace_id, id)` where practical).
Evaluate PostgreSQL RLS in Sprint 2.

## Migrations
Django migrations only; backward-compatible changes; no destructive migration without approval.

## Sprint 2 — implemented tables
`workspaces_workspace` (profile fields, `data_region`, `created_by`), `workspaces_membership` (unique `(workspace,user)`, **partial unique index: one owner per workspace**, role `CHECK`), `workspaces_invitation` (`token_hash` sha256 unique, partial unique pending invitation per workspace+email, role never owner), `audit_auditlog` (append-only). All four have RLS enabled and forced; policies are in `apps/workspaces/migrations/0002_row_level_security.py` and `apps/audit/migrations/0002_append_only_and_rls.py`.
