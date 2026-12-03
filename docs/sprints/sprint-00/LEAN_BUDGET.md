# Lean Budget Plan (ADR-0008)
Rule: spend nothing until needed. Never weaken security/isolation/testing to save money. Prices are **not** listed where unknown.

| Cost item | When it appears | Cheapest viable option | Risk / what could break | Upgrade trigger |
|---|---|---|---|---|
| Dev infrastructure | Sprint 1+ | Local Docker Compose | Works only on owner's machine | Never needed for MVP |
| CI | Sprint 1 | GitHub Actions free tier (limits to verify in Sprint 1) | Minutes quota | Quota hit → optimize/cache |
| Source hosting | Sprint 1 | GitHub free private repos (verify) | — | Team growth |
| WhatsApp test | Sprint 3 | MockProvider; Meta test number if its terms allow (verify) | Test limits | Pilot customer |
| WhatsApp messages | Pilot | Customer pays Meta directly (Model A, pending verification) | Customer cost friction | Reconsider resale only with demand + finance plan |
| AI | Sprint 6 | Mock/recorded in dev; cheapest model that passes Arabic quality test; per-plan usage caps | Quality vs cost; cross-border data | Measured quality shortfall |
| Email sending | Sprint 9 | Customer's own SMTP/Gmail via their credentials; provider free tier for platform emails (verify) | Deliverability | Volume growth |
| Google APIs | Sprint 9 | Free quotas (verify; OAuth app verification may be required) | Verification delays | Quota hit |
| Error monitoring | Sprint 11 | Free tier/self-hosted option (verify) | Limited retention | Real incidents |
| Hosting (pilot) | Before pilot | One small Egypt-hosted VM/bare metal; quotes needed (task S0-T10) | Single point of failure | Uptime/load requirements |
| Backups | Before pilot | Scheduled pg_dump to second Egypt location | Restore never tested | Test restore monthly |
| Domain + TLS | Before pilot | Domain registration (price unknown), Let's Encrypt free TLS | — | — |
| Payment gateway | Sprint 10 | Defer; manual invoicing for pilot | Manual work | First paying customers |
| Legal consult | Before pilot | One-time lawyer consultation (cost unknown — ask for quote) | Wrong assumptions | Any real customer data |
| PDPC license/permit | Possibly before real data | Unknown fees — ask lawyer | Non-compliance | Before processing real customer data |

## What is NOT saved on
Tenant isolation tests, encrypted credentials, webhook signature verification, backups, documentation.
