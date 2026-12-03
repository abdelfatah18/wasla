# ADR-0008: Lean Budget policy
- **Status:** **Accepted** (owner, 2026-11-07)
- **Decision:** Spend nothing until a concrete need exists. For every problem present: (1) cheapest solution that meets the requirement, (2) what could break, (3) when to upgrade. Never save money by weakening tenant isolation, secrets handling, testing, or documentation. If no cheap option preserves security/reliability, say so explicitly.
- **Consequences:** Local Docker development, mock providers, free tiers where verified, single small server, deferred payment gateway. See `docs/sprints/sprint-00/LEAN_BUDGET.md`.
