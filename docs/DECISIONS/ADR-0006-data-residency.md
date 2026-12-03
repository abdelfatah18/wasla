# ADR-0006: Production data for Egyptian customers is hosted in Egypt; region is a per-workspace setting
- **Status:** Proposed (legal confirmation pending)
- **Date:** 2026-11-07
- **Context:** Egypt's PDPL Executive Regulations (Decision 816/2025) require a PDPC license/permit for cross-border transfer, described by law-firm sources as including cloud storage; enforcement was expected from 1 Nov 2026. Owner has no budget for licenses or premium hosting now.
- **Decision:** (1) Development/CI use synthetic data only, anywhere. (2) Pilot and production for Egyptian customers run on Egypt-hosted infrastructure, chosen by verified price comparison. (3) `workspace.data_region` exists from day one; architecture is container-based and vendor-neutral so a Gulf deployment can be a separate stack later. (4) Backups stay in Egypt. (5) A one-time consultation with an Egyptian data-protection lawyer happens before the first real customer.
- **Consequences:** + Avoids transfer licensing for core data. − Fewer hosting options, more self-management. AI and email/Sheets integrations may still cause transfers → tracked in ADR-0005 and risk register.
- **Not legal advice.**
