# Product Requirements Document — WASLA

**Name:** WASLA (وصلة) · **Tagline EN:** Connect. Automate. Grow. · **Tagline AR:** وصّل شغلك كله.. بذكاء.
**Status:** Draft v0.1 for owner approval · **Date:** 2026-11-07

## 1. Vision
WASLA is a business operating and automation layer. It connects the tools a business already uses, centralizes conversations and operational data, automates repetitive processes with AI assistance, and keeps humans in control of important decisions.

It is **not** just a chatbot, a CRM, a WhatsApp inbox, or a workflow editor.

## 2. Problem statement
Small and growing businesses in Egypt receive orders and inquiries over WhatsApp. They lose messages, forget follow-ups, keep orders in notebooks or sheets, and re-type data between tools. They cannot afford or operate heavy ERP/CRM suites.

## 3. Personas
| Persona | Description | Main need |
|---|---|---|
| **Mona — Owner, small shop (Segment A)** | Runs an online clothing/food shop from a phone; 1–3 staff; WhatsApp only | Never miss a customer; track orders simply; no technical setup |
| **Karim — Operations lead, growing business (Segment B)** | 5–20 staff; WhatsApp + Google Sheets + email | Stop manual copy between tools; assign and track follow-ups |
| **Hala — Sales/support agent** | Answers customers all day | Fast inbox, customer history, suggested replies she can edit |
| **Tarek — Ops/IT manager (Segment C, later)** | Multiple systems | Permissions, approvals, audit, execution monitoring |

MVP optimizes for Mona, Karim and Hala. Tarek's needs are designed for (roles, audit, approvals) but not fully built.

## 4. User journeys (MVP)
1. **Onboarding:** register → verify email → create workspace → fill business profile → connect WhatsApp (guided, with clear status) → invite team.
2. **Daily inbox:** message arrives → appears in inbox, unanswered indicator → agent opens conversation → sees customer history → AI suggests reply (human edits/sends) → assigns or adds internal note.
3. **Order from chat:** agent opens conversation → "Create order" → AI pre-fills extracted fields (never prices/availability it was not given) → agent confirms → order linked to customer.
4. **Follow-up:** agent creates follow-up with due date/assignee → reminder notification → overdue highlighted.
5. **Automation:** owner picks a template ("notify me if a conversation is unanswered 2h") → configures → tests → enables → sees execution history and failures.

## 5. MVP scope (in) vs later (out)
**In (modules A–M of the master prompt, with the lean constraints below):**
Auth & accounts · Workspaces & team (RBAC, invitations) · WhatsApp Cloud API · Inbox · Customers (CRM-lite) · Orders · Follow-ups & tasks · AI assistant (classify, extract, summarize, suggest) · Workflow builder (templates first) · Workflow engine · Integrations: WhatsApp, Google Sheets, Email · Dashboard (real metrics only) · Subscription/usage architecture · AR/EN with RTL.

**Out of MVP:** CRM/ERP connectors, native mobile apps, other messaging channels, enterprise SSO, marketplace, multi-region active-active, complex multi-level approval chains, public API for third parties.

**Scope-risk note:** the full visual canvas editor (Sprint 7) is the most schedule-risky item. Default plan: templates + form-based step builder first; canvas only if time allows (decision at Sprint 7 planning).

## 6. Functional requirements (summary, IDs for traceability)
- **FR-AUTH:** register, login/logout, password reset, email verification, profile.
- **FR-WS:** create workspace, business profile, settings, invite members, roles (Owner, Admin, Agent, Viewer), activity history, user in multiple workspaces.
- **FR-WA:** connect WABA credentials securely; verified webhook; receive/send messages; delivery status; conversation association; visible connection status and errors.
- **FR-INBOX:** list, search, filter, assign, internal notes, status, unanswered indicator, responsive.
- **FR-CUST:** profiles, contacts, tags, notes, activity, search.
- **FR-ORD:** create from conversation, number, customer link, items/description, quantity, price (only if supplied), delivery info, status, notes, history.
- **FR-TASK:** follow-ups/tasks with assignee, due date, priority, status, customer link, notifications, overdue.
- **FR-AI:** classification, intent, extraction, missing-info detection, summaries, reply suggestions, workflow drafting from natural language. All outputs schema-validated, confidence-aware, with safe fallback; sensitive actions need human approval.
- **FR-WF:** triggers, conditions, actions, test run, enable/disable, history, templates, draft/published.
- **FR-ENG:** background execution, status, logs, retries, timeouts, idempotency, human approval step, cancellation where safe, recovery; no silent failures.
- **FR-INT:** integration abstraction; Sheets; Email; directory; connection status.
- **FR-DASH:** metrics derived only from real data.
- **FR-BILL:** plans, limits, usage, status, history behind a provider abstraction.
- **FR-I18N:** Arabic/English, RTL/LTR, locale formatting.

## 7. Non-functional requirements
- **Security:** tenant isolation enforced server-side; RBAC; encrypted secrets; audit log; rate limiting; validated input; no secrets in repo/frontend.
- **Privacy/Compliance:** Egyptian PDPL (Law 151/2020 and Executive Regulations 816/2025) considered by design; data minimization; `data_region` per workspace.
- **Reliability:** idempotent webhooks, retries with backoff, dead-letter handling, visible failures.
- **Performance (initial targets, to be validated in Sprint 11):** inbox list p95 < 500 ms for 10k conversations per workspace on a single small server; webhook ack < 1 s (processing async).
- **Accessibility:** WCAG 2.1 AA target for core flows.
- **Maintainability:** modular monolith, typed contracts, tests for business rules, ADRs.
- **Cost:** Lean Budget policy (ADR-0008).

## 8. Explicit non-goals / honesty rules
- No fabricated metrics, testimonials, logos or case studies on the marketing site.
- AI never invents prices, availability or order details.
- We do not claim ordinary (non-API) WhatsApp accounts can be integrated.
- No "enterprise-ready" claims until security/reliability/testing criteria are actually met.

## 9. Success criteria for the MVP (to be confirmed with owner)
Pilot with 1–3 real businesses, end-to-end flow (message → inbox → order → follow-up → automation) working without developer intervention, zero cross-tenant leaks in tests, failures always visible. Numeric targets: **TBD with owner** — not invented here.
