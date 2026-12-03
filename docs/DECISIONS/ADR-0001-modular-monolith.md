# ADR-0001: Modular monolith
- **Status:** Proposed (awaiting owner approval)
- **Date:** 2026-11-07
- **Context:** Two-person team (owner + AI), minimal budget, product still being validated.
- **Decision:** One Django codebase organized into domain modules; Celery workers share the codebase; one SPA. No microservices.
- **Consequences:** + Simple to build, test, deploy and run on one small server. − Requires discipline to keep module boundaries (enforced by dependency rules and reviews). Split a module out only with a documented technical reason.
- **Alternatives:** Microservices (rejected: operational cost, no need).
