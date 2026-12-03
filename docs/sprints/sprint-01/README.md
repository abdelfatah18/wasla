# Sprint 01 — Project Foundation

Status: **1a (backend/Docker/auth) and 1b (frontend, i18n/RTL, design-system base, typed client) delivered; awaiting owner review.**

| Task | Status |
|---|---|
| S1-T1 repo structure | Done |
| S1-T2 backend setup | Done (`manage.py check` passes; settings per env; pinned deps) |
| S1-T3 Docker Compose | Written for 6 services; **NOT executed** (no Docker in build sandbox) — owner to run once |
| S1-T4 frontend setup | Done: `npm test`/`build`/`typecheck` run and pass; lock file committed |
| S1-T5 i18n + RTL/LTR | Done: language switch flips `lang`/`dir`; Arabic font self-hosted. Not eyeballed in a browser |
| S1-T6 design-system base | Tokens + 7 core components, AA contrast verified by test. Remaining components deferred (see DESIGN_SYSTEM.md) |
| S1-T7 auth | Done: API + UI, throttling, tests |
| S1-T8 OpenAPI + typed client | Done, with CI drift check |
| S1-T9 CI | Backend + frontend jobs written; not run on GitHub |
| S1-T10 tests | Backend 32 + frontend 60, executed and passing |
Reports: `SPRINT_1A_REPORT.md`, `SPRINT_1B_REPORT.md`.
