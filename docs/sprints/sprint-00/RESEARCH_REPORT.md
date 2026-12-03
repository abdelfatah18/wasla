# Sprint 0 Research Report
Date of research: 2026-11-07. Findings come from web sources; many are secondary (blogs, law-firm notes). Items marked **UNVERIFIED** must be confirmed from official sources before they drive decisions. No prices below are invented; where I did not find a figure, it says so.

## 1. WhatsApp Business Platform
**Found**
- Meta moved from conversation-based to per-message pricing on 1 July 2025; charges apply to delivered messages by category and recipient market (eesel, QuickReply, Meta developer docs).
- Meta states it updates prices only on the first day of each quarter (1 Jan/Apr/Jul/Oct) (Meta developer docs: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing).
- Providers/BSPs may add markups on top of Meta's rate (several vendor blogs).
- Meta's docs now list a Meta Business Agent product with token-based pricing — not relevant to MVP.
**Conflicts / UNVERIFIED**
- Some sources (Sleekflow, Visito) say from 1 Oct 2026 service replies and utility messages inside the 24h window become chargeable; Meta's page lists service as a fixed-rate category without stating the free window in the excerpt I read. **Verify on Meta's official rate card.**
- **Egypt rates: not found.** Only India/Brazil examples appeared.
- Whether a customer can connect their own WABA to WASLA without WASLA being a Tech Provider/Solution Partner: **not verified**.
**Action:** verify in Sprint 3 planning from Meta docs; keep Model A (ADR-0004) as proposal.

## 2. n8n license
**Found** (n8n official FAQ: https://docs.n8n.io/n8n-community-license/community-license/license-faq)
- Community/Sustainable Use License allows n8n as a backend engine only if end users do not access the n8n UI or configure workflows.
- The FAQ gives "SaaS platform with embedded workflow builder" (users build their own automations via a custom UI) as **not allowed**; Enterprise license is the route.
- Activepieces' blog (a competitor, interested party) claims its core is MIT — **UNVERIFIED**, check the official repo/license before any use.
**Decision impact:** ADR-0003.

## 3. Payments in Egypt
**Found**
- Paymob: Subscriptions via tokenized cards (https://paymob.com/en/subscriptions); subscriptions API (create/suspend/resume plans) per API directory.
- Fawry Accept: subscriptions & billing for monthly/annual cycles (https://atfawry.com/solutions/subscriptions-and-billing).
- A Cairo-based integrator blog (Kolonell, Oct 2026) says recurring charges on Egyptian cards are possible via some local gateways with tokenization but acceptance is lower; suggests Stripe Billing via a European/US entity for international customers (0.7% — vendor blog, **UNVERIFIED**).
- Fee figures (e.g., Fawry 2.75% + 3 EGP) came from a competitor vendor's blog — **do not rely on them**.
- Egyptian VAT 14% and ETA e-receipt/e-invoicing obligations for SaaS: mentioned by a vendor blog — **UNVERIFIED; confirm with an Egyptian accountant.**
**Decision impact:** ADR-0007 (defer).

## 4. Egypt PDPL and data residency
**Found** (Al Tamimi/Mondaq, Chambers, Clyde & Co, Forvis Mazars, Kennedys, Access Partnership)
- Law 151/2020; Executive Regulations issued by Ministerial Decision 816/2025 on 1 Nov 2025; in force 2 Nov 2025.
- Enforcement expected from 1 Nov 2026 (end of one-year grace) — **confirm the exact status with a lawyer**.
- Most controllers/processors need a license or permit from the Personal Data Protection Centre (PDPC).
- Cross-border transfers require a separate PDPC license/permit (Reg. Art. 16 per Chambers); fee for transfer license = 50% of controller/processor license fee (Art. 27). Transfers also need destination adequacy and consent per the summaries. One source says this includes cloud storage.
- Mandatory breach notification; law has extraterritorial reach.
- Unlicensed cross-border transfer carries criminal sanctions (secondary source).
**Not found:** actual license fee amounts, processing times, registration thresholds → ask a lawyer.
**Decision impact:** ADR-0006, ADR-0005.

## 5. Hosting in Egypt
**Found**
- Telecom Egypt data center (Abou Rawash, Giza) with colocation/bare-metal offered via Zenlayer (SOC 2 Type II, ISO 27001 per vendor).
- Cloud4C in-country cloud with Telecom Egypt (announced Nov 2022, for local data-hosting needs).
- Huawei Cloud has a Cairo region (vendor press).
- ~13 colocation data centers around Cairo per a 2018-era article (dated).
- **Not found:** any AWS/Azure/GCP Egypt region (not proven absent), and **no prices** for any provider.
**Action:** price/terms comparison is a follow-up task (see backlog S0-T10) — request quotes; do not guess.

## 6. AI provider costs
Not researched in Sprint 0 on purpose: needs Arabic-dialect quality tests and current price sheets (Sprint 6). Dev/CI uses mocks (zero cost).

## 7. Sources (visited via search on 2026-11-07)
- Meta pricing docs: developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- eesel.ai, quickreply.ai, sleekflow.io, visitoai.com, typebot.com WhatsApp pricing guides (secondary)
- docs.n8n.io license FAQ; activepieces.com n8n-license articles (competitor)
- paymob.com/en/subscriptions; atfawry.com subscriptions; kolonell.com recurring billing Cairo; dodopayments.com (competitor)
- tamimi.com / mondaq.com, chambers.com, clydeco.com, forvismazars.com, kennedyslaw.com, accesspartnership.com (PDPL)
- zenlayer.com Cairo; Cloud4C press (2022); old.w.media Huawei Cloud Cairo
