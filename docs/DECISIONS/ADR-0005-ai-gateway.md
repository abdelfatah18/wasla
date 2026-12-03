# ADR-0005: Provider-agnostic AI Gateway with validated structured outputs
- **Status:** Proposed
- **Date:** 2026-11-07
- **Decision:** All AI calls go through one gateway with separate layers (providers, prompts, schemas, orchestration, usage, errors). Outputs are schema-validated with confidence; invalid or low confidence → safe fallback (no action). AI proposes; humans/policies authorize sensitive actions. Customer messages are treated as untrusted input. Mock provider in dev/CI.
- **Cross-border note:** sending message text to an external provider outside Egypt is a data transfer under the PDPL sources reviewed. Mitigations to evaluate in Sprint 6: PII minimization, explicit consent, local/in-region model if quality allows, legal review.
- **Consequences:** + Vendor flexibility and cost control. − Extra abstraction; Arabic-dialect quality must be measured before choosing a provider.
