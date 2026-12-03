# Product Roadmap — 12 Execution Sprints

No calendar dates are committed (accepted decision A3). Each Sprint ends with an acceptance gate and owner approval.

| Sprint | Objective | Key deliverables | Main risk |
|---|---|---|---|
| 0 | Discovery & architecture | PRD, ADRs, DB design, sitemap, backlog | Over-planning; keep it lean |
| 1 | Foundation | Docker dev env, Django/DRF, React/Vite/TS, CI, auth, design-system base, first tests | Dependency/version choices |
| 2 | Workspaces & team | Workspaces, memberships, RBAC, invitations, onboarding, **tenant isolation tests** | Isolation design errors are costly later |
| 3 | WhatsApp | Provider abstraction, credential storage, webhook verification, in/out messages, idempotency, mock provider | Meta verification/approval delays |
| 4 | Inbox & customers | Inbox UI, assignment, notes, search, filters, customer profiles | UI complexity on mobile |
| 5 | Orders & follow-ups | Orders, tasks, reminders, notifications, activity history | Scope creep into full CRM |
| 6 | AI assistant | AI Gateway, classification, extraction, summaries, suggestions, usage tracking, review controls | Arabic dialect quality; cross-border data (PDPL) |
| 7 | Workflow builder | Data model, triggers/conditions/actions, templates, editor, validation, draft/publish | Biggest schedule risk (canvas editor) |
| 8 | Workflow engine | Execution, retries, timeouts, idempotency, approvals, recovery, critical-path tests | Correctness under failure |
| 9 | Integrations | Google Sheets, Email, directory, provider guide | OAuth/verification requirements |
| 10 | Analytics & billing | Real dashboard, usage, plans, limits, billing architecture, gateway only if confirmed | Gateway/tax decisions |
| 11 | Quality & production readiness | Security & isolation review, perf, a11y, AR/EN QA, E2E, monitoring, backups | Findings may force rework |
| 12 | Launch & pilot | Deployment, runbooks, guides, pilot onboarding, release notes, acceptance report | Legal/hosting readiness |

## Dependencies
`1 → 2 → 3 → 4 → 5`; Sprint 6 needs 3–4; Sprint 7 needs 2, 5, 6; Sprint 8 needs 7; Sprint 9 needs 8; Sprint 10 needs 8; Sprint 11 and 12 need everything.

## Scope-control levers (if time slips)
1. Workflow canvas → templates + form builder (Sprint 7).
2. Email integration after Sheets, or reduced to "send email" action only (Sprint 9).
3. Payment gateway integration deferred; ship plans/limits/usage without charging (Sprint 10).
