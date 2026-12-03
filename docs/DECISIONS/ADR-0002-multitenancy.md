# ADR-0002: Multi-tenancy via shared database + workspace_id
- **Status:** Proposed
- **Date:** 2026-11-07
- **Context:** SaaS with many small tenants; strong isolation is mandatory; budget is minimal.
- **Decision:** Single PostgreSQL database; every tenant-owned table has NOT NULL `workspace_id`; all access goes through workspace-scoped managers/services; authorization derived from membership; automated cross-tenant tests for every resource. Evaluate PostgreSQL Row-Level Security as defense in depth in Sprint 2.
- **Consequences:** + Cheapest and simplest to operate. − A scoping bug can leak data → mitigated by mandatory isolation tests, 404 on foreign resources, review in Sprint 11. Enterprise customers needing dedicated DBs are out of scope for now.
- **Alternatives:** Schema-per-tenant / database-per-tenant (rejected for MVP: migration and ops cost).
