# ADR-0003: Build our own workflow engine; do not embed n8n Community
- **Status:** Proposed
- **Date:** 2026-11-07
- **Context:** WASLA lets customers build their own automations. n8n's Community (Sustainable Use) license FAQ states that a SaaS platform with an embedded workflow builder for end users is **not allowed** even if the n8n UI is hidden, and points to an Enterprise license for that architecture (source in research report).
- **Decision:** Build a small purpose-built engine (trigger → conditions → actions, optional approval step) on Celery + PostgreSQL state. Do not embed n8n Community.
- **Consequences:** + No license risk; full control over multi-tenancy, audit, Arabic UX. − We own correctness (retries, idempotency, recovery) → heavy testing in Sprint 8. Scope kept intentionally narrow. Other engines (e.g., Activepieces) may be reviewed only after verifying their license from the official repository.
- **Alternatives:** n8n Enterprise (cost, unknown), Temporal (heavy infra), third-party engines (license unverified).
