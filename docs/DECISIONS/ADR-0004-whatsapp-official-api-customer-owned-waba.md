# ADR-0004: Official WhatsApp Cloud API; customer owns the WhatsApp Business Account ("Model A")
- **Status:** Proposed — feasibility details **not yet verified** against Meta's official docs
- **Date:** 2026-11-07
- **Context:** Only the official Business Platform may be used. Meta charges per delivered message by category and country (rates change quarterly). We do not want to become a financial intermediary for message costs.
- **Decision (proposed):** Each customer connects their own WABA and pays Meta directly; WASLA charges only its subscription. No resale of messaging in the MVP. Development uses a `MockProvider`.
- **Open items to verify (Sprint 0 follow-up / Sprint 3):** whether WASLA must be a Meta Tech Provider/Solution Partner for customers to connect via embedded signup; billing flow in that case; Egypt rates; whether service replies became chargeable from 2026-10-01 (sources conflict); template approval rules; test-number limits.
- **Consequences:** + No messaging cost or debt risk for WASLA. − Customer onboarding includes Meta verification (friction) → guided UI and docs. Customer cost transparency must be shown in pricing/FAQ.
