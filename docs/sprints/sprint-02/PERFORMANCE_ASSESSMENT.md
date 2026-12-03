# Sprint 2 — Performance assessment

**Targets** (based on Google's "good" Core Web Vitals thresholds and common SaaS expectations; I did **not** benchmark named competitors — that needs measuring their products, which I can't do from here): LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1; API p95 ≤ 300 ms for reads, ≤ 150 ms for simple lookups; initial JS ≤ 200 kB gzip.

## Measured (executed)
Environment caveat: **1 vCPU sandbox** shared by Django, PostgreSQL and the load generator, so absolute numbers are pessimistic and concurrency-10 rows mostly show queueing on one core. The single-request rows are the meaningful ones.

**Row-Level Security cost** (1M rows, 2000 workspaces, `infrastructure/benchmarks/`):
| query | no RLS p50 / p95 | RLS (FORCE) p50 / p95 |
|---|---|---|
| inbox-style list, LIMIT 50 | 0.28 / 0.47 ms | 0.28 / 0.40 ms |
| count by status | 1.19 / 1.55 ms | 1.17 / 1.43 ms |
No measurable overhead; no context ⇒ 0 rows; with context ⇒ exactly one workspace.

**API latency**, gunicorn (2 workers), restricted DB role (RLS active), workspace with 101 members and 3000 audit rows, 300 requests per cell:
| endpoint | before: p50 / p95 | after persistent DB connections: p50 / p95 | req/s (conc. 1) |
|---|---|---|---|
| `GET /health/` | 9.1 / 11.7 ms | **1.5 / 1.8 ms** | 640 |
| `GET /workspaces/` | 16.3 / 20.9 | **4.4 / 4.8** | 218 |
| `GET /workspaces/{id}/members/` (101) | 19.6 / 25.0 | **9.4 / 14.1** | 98 |
| `GET /workspaces/{id}/audit-log/?limit=50` | 21.0 / 24.0 | **6.9 / 8.8** | 140 |
The big win came from `CONN_MAX_AGE=60` (a new DB connection per request was costing ~8–12 ms). It is safe for isolation because the tenant context is transaction-local (test + live run on reused connections). All requests returned 200 (0 errors).

**Frontend production build:** initial JS **≈ 154 kB gzip** (main 123.6 kB + shared chunk 30.5 kB), CSS 4.5 kB gzip; workspace pages are lazy chunks of 0.3–2.1 kB gzip each; fonts are self-hosted (Arabic 400/500/600/700 ≈ 43–46 kB each, loaded on demand by unicode-range) — no third-party requests. Within the 200 kB budget.

## Guards added
Query-count test (members list stays constant at 29 members → no N+1); pagination caps (`audit limit ≤ 100`); indexes on `(workspace, created_at)` for audit and on `membership.user`; `Cache-Control: no-store` on API (security over caching for tenant data).

## Not measured / next
Lighthouse / real-device Web Vitals (no browser in the sandbox) · load on production-like hardware · caching strategy (Redis for read-heavy data once features exist) · image/asset CDN · DB connection pooler (pgbouncer, transaction mode is compatible) · compression and HTTP/2 at the reverse proxy.
