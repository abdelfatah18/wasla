# Technical Debt & Deferred Decisions

| ID | Item | Why deferred | Revisit |
|---|---|---|---|
| TD-001 | Payment gateway not chosen | No customers yet; Lean Budget (ADR-0007/0008) | Sprint 10 |
| TD-002 | PostgreSQL RLS not decided | Needs prototype | Sprint 2 |
| TD-003 | Auth mechanism (session vs JWT) | Needs SPA/auth design | Sprint 1 |
| TD-004 | Hosting provider for pilot | Needs verified price comparison | Before pilot (Sprint 11–12) |
| TD-005 | AI provider and model | Needs Arabic quality test + cost | Sprint 6 |
| TD-006 | Error monitoring tool | Lean Budget; free tier first | Sprint 11 |
| TD-007 | Workflow canvas editor | Highest schedule risk | Sprint 7 |

No code debt yet.

## Added in Sprint 1a
- Emails are sent synchronously inside the request; move to Celery + `transaction.on_commit` before real SMTP (Sprint 2).
- Login throttling is per-IP only; add per-account lockout/backoff before pilot (Sprint 11 security review).
- Dependencies pinned (direct only) without hash-locking; Docker images pinned by major tag, not digest.
- `django.request` log lines are emitted after the request-id context resets (show `request_id: "-"`); app-level logs carry the id.
- No Django admin (intentional: smaller attack surface). Add a locked-down admin only if needed.
- HSTS defaults to 1 hour in production; raise after pilot HTTPS is verified.

## Added in Sprint 1b
- Django's built-in "password too short" message has no Arabic translation in this setup (other validators do). The UI blocks short passwords client-side in Arabic first; add a custom validator with own ar/en strings (Sprint 2).
- Changing the UI language does not yet update the user's saved `locale` (which decides the email language). Add a `PATCH /auth/me/` call from the language switcher when logged in.
- No browser/visual verification yet (no headless browser in the build sandbox): layouts are covered by component tests + class-level RTL guard, not screenshots. Add Playwright smoke tests in CI (Sprint 2).
- Frontend Docker image is a dev server; a production build/serve image belongs to deployment work (Sprint 11).
- Remaining design-system components are deferred (see DESIGN_SYSTEM.md); no Storybook/doc site yet.

## Added in Sprint 2
- Invitation e-mails are sent synchronously (same item as verification e-mails): move to Celery + `on_commit` (Sprint 3).
- No recovery path if the sole Owner loses their account; add support-assisted recovery (Sprint 11).
- Audit entries contain actor/target e-mails: define retention and PDPL erasure policy (Sprint 11).
- Per-user throttles only: add per-workspace/global limits and a WAF/CDN at deployment for distributed abuse.
- Content-Security-Policy and other browser headers must be set by the reverse proxy serving the SPA (Sprint 11).
- Background tasks touching tenant data are not implemented yet; each must use `tenant_context()` and add isolation tests.
- Workspace deletion deferred (needs PDPL-compliant erasure design).
- UI: timezone list is a short curated list; no member search/pagination (fine until teams are large); invitation e-mails are not shown in-app when SMTP is not configured.
- Frontend not exercised in a real browser (RTL visual QA, Lighthouse) and Playwright smoke tests are still pending.
