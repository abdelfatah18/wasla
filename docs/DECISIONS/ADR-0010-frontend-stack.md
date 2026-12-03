# ADR-0010: Frontend stack and conventions
- **Status:** Accepted for Sprint 1b (low-cost to revisit; owner may veto)
- **Decision:** React 19 + TypeScript + Vite + Tailwind CSS 4; React Router; TanStack Query (server state); React Hook Form + Zod; **react-intl** (FormatJS, ICU messages) for i18n; **openapi-typescript + openapi-fetch** for a typed client generated from the backend OpenAPI; Vitest + Testing Library.
- **Fonts:** IBM Plex Sans Arabic (Arabic) + Inter (Latin), self-hosted through `@fontsource` packages (SIL OFL) — no external font requests.
- **Components:** hand-written accessible primitives (Button, Field, Alert, Card, Spinner, LanguageSwitcher) instead of a UI kit for now; add a headless library (e.g. Radix) when Dialog/Dropdown/Tabs are first needed.
- **Conventions:** logical CSS only (`ms/me/ps/pe/start/end`) enforced by a test; Arabic default, Western digits by default (`ar-EG-u-nu-latn`); all user-visible strings in `src/i18n/messages.ts` with compile-time key parity; backend validation messages are localised via `Accept-Language`.
- **Pinned:** TypeScript 5.9.3 (openapi-typescript 7 needs the TS 5 compiler API; TS 7 breaks it).
