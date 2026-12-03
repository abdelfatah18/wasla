# ADR-0007: Billing behind a provider abstraction; gateway chosen in Sprint 10
- **Status:** Proposed
- **Date:** 2026-11-07
- **Context:** Paymob and Fawry Accept both advertise recurring/subscription features; recurring charges on Egyptian cards may have lower acceptance (secondary source); tax/e-invoicing obligations are unverified.
- **Decision:** Build plans, limits, usage and subscription state internally; define a `PaymentProvider` interface; select and implement a gateway only when there is a paying customer and the comparison (fees, recurring support, settlement, invoicing/tax) is documented from official sources.
- **Consequences:** + No premature integration or fees. − Billing flows are manual or disabled until Sprint 10+.
