# Risks & Assumptions
| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | WhatsApp costs/feature changes hurt small customers | M | H | Customer pays Meta directly; show cost transparently; verify rates |
| R2 | Meta verification/approval delays | H | M | Mock provider; start verification early |
| R3 | Customer onboarding friction (Meta business verification) | H | H | Guided flow, docs, optional paid setup help (later) |
| R4 | Arabic-dialect AI quality | M | M | Measure before choosing provider; human review; fallbacks |
| R5 | PDPL: cross-border transfer via AI/Sheets/Email | M | H | Egypt-hosted core data; PII minimization; consent; legal advice |
| R6 | Unknown PDPC licensing cost/time | M | H | Lawyer consultation before real data; synthetic data meanwhile |
| R7 | MVP scope too large for two people | H | H | Scope levers in roadmap; templates before canvas |
| R8 | Tenant isolation bug | L–M | Critical | Scoped managers, mandatory tests, review S11 |
| R9 | Workflow engine correctness | M | H | Narrow scope; heavy tests S8 |
| R10 | Single-server hosting failure | M | M | Tested backups; runbook; upgrade trigger |
| R11 | Payment gateway recurring acceptance/tax unknowns | M | M | Defer; manual invoicing for pilot |
| R12 | Hosting providers in Egypt: unknown price/quality | M | M | Collect quotes before pilot |

## Assumptions (A1–A5 accepted by owner; others pending)
A1 Egypt first, Gulf later · A2 Owner + AI team · A3 No binding launch dates · A4 Lean budget · A5 Synthetic data until pilot · P1 (pending) Model A for WhatsApp billing · P2 (pending) Single-language-first not required: AR+EN from start.
