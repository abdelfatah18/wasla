# Sprint 02 — Workspaces, team & tenant isolation

Status: **delivered, awaiting owner review.**

| Task | Status |
|---|---|
| S2-T1 workspace + business profile | Done (API + UI) |
| S2-T2 memberships & roles | Done; roles enforced on the server |
| S2-T3 invitations | Done (hashed single-use tokens, verified-email binding) |
| S2-T4 onboarding UI | Done: onboarding, switcher, members, settings, accept-invite. Not eyeballed in a browser |
| S2-T5 isolation infrastructure | Done: ORM guard + RLS + restricted DB role + startup guard |
| S2-T6 isolation test suite | Done: matrix over every endpoint, SQL-level RLS tests, coverage enforcement |
| S2-T7 audit log | Done, append-only at 3 levels |
| S2-T8 RLS evaluation | **Adopted** — measured overhead ≈ 0 (see ADR-0011) |
Reports: `SPRINT_2_REPORT.md`, `SECURITY_RISK_ASSESSMENT.md`, `PERFORMANCE_ASSESSMENT.md`.
