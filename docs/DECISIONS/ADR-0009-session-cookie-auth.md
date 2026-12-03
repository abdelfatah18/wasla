# ADR-0009: SPA authentication via server-side session cookie
- **Status:** Accepted (owner approved 2026-11-08; implemented in Sprint 1a)
- **Date:** 2026-11-07
- **Context:** Open question 4 (session cookie vs JWT). The SPA and API are served from the same origin (Vite dev proxy locally, reverse proxy in production). Small team, security-first, no budget for extra infrastructure.
- **Decision:** Django session cookie (`HttpOnly`, `SameSite=Lax`, `Secure` in production) + CSRF protection (token from `GET /api/v1/auth/csrf/`, sent as `X-CSRFToken`). No tokens in JavaScript-readable storage. Passwords hashed with Argon2. Sessions are invalidated automatically when the password changes/resets.
- **Consequences:** + Nothing to steal via XSS (cookie not readable), logout/revocation is immediate, no refresh-token logic, fewer moving parts. - Mobile/third-party API clients would need a token mechanism later (additive: a separate API-key/token auth class for integrations, no change to the SPA). Requires same-origin deployment (no CORS needed).
- **Alternatives:** JWT in memory/localStorage (XSS exposure, revocation complexity) - rejected for MVP.
- **Reversibility:** Low cost to change before Sprint 2 (only `accounts` views and the frontend client touch it).
