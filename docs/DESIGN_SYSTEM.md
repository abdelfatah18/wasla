# Design System — WASLA (initial direction, Sprint 0)

Status: Direction only. Final tokens are produced in Sprint 1 and may be adjusted after owner review. No brand assets exist yet (open question 6).

## Brand feel
Serious international SaaS: calm, precise, trustworthy. Clean hierarchy, generous whitespace, subtle motion, high-quality empty/loading/error states.

## Color direction (proposed — values to be confirmed in Sprint 1)
| Role | Direction |
|---|---|
| Primary / brand | Deep navy (headings, sidebar, primary surfaces in dark areas) |
| Action | Professional blue (primary buttons, links, focus) |
| Accent | Cyan/teal (highlights, success-adjacent accents, charts) |
| Surfaces | White and cool neutrals |
| Semantic | Success, warning, danger, info — distinct from brand colors |
Rules: color is used intentionally; contrast must meet WCAG 2.1 AA; do not rely on color alone for status.

## Typography
- Arabic: a modern Arabic UI typeface with proper weights (candidates: IBM Plex Sans Arabic, Noto Sans Arabic, Cairo — to be compared in Sprint 1; check license and self-host to avoid external requests).
- Latin: a clean sans-serif (candidate: Inter or IBM Plex Sans).
- Numbers: locale-aware formatting; decide Western vs Arabic-Indic digits as a user/locale setting.

## RTL/LTR
- Use CSS logical properties (`margin-inline-start`, `padding-inline`, etc.) and Tailwind logical utilities; no left/right hardcoding.
- Mirror directional icons (arrows, chevrons); do not mirror logos, media controls, or numerals.
- Test every screen in both directions; Arabic layouts are designed, not just mirrored.

## Components (built in Sprint 1, extended per feature)
Button, Input, Select, Textarea, Checkbox/Radio/Switch, Dialog, Drawer, Dropdown, Tabs, Toast, Table, Badge/Status pill, Avatar, EmptyState, Skeleton/Loading, ErrorState, Form field + validation message, Navigation (sidebar/top bar), Page header. Built on accessible primitives (e.g., Radix-based or headless library — choose in Sprint 1; check licenses).

## Screen design rule
Every screen documents: who uses it, what they are trying to do, the primary action, and what happens after.

## Marketing site honesty
No fabricated testimonials, logos, metrics or case studies.

## Sprint 1b — implemented foundation
**Tokens** live in `frontend/src/index.css` (`@theme`). Final values proposed for owner review (no brand assets exist yet — open question 6):
navy-900 `#0b1f3a`, brand-600 `#1d4ed8`, brand-700 `#1e40af`, accent-700 `#0e7490`, ink `#0f172a`, muted `#475569`, line `#64748b`, surface `#ffffff`, canvas `#f1f5f9`; semantic danger-700 `#b91c1c`, success-700 `#15803d`, warning-700 `#b45309`, info-700 `#0369a1` (each with a `-50` tint).
**Contrast:** `src/test/contrast.test.ts` parses the tokens and asserts WCAG 2.1 AA (>=4.5:1 for 17 text pairs, >=3:1 for input borders and the focus ring). A first run caught a failing border colour (2.56:1) which was fixed.
**Typography:** IBM Plex Sans Arabic for `lang=ar`, Inter otherwise; both self-hosted.
**Built components:** Button (primary/secondary/ghost, loading), Field (label, hint, error, aria wiring), Alert (danger/success/warning/info, `role=alert|status`), Card, Spinner, LanguageSwitcher, AuthLayout. Minimum touch target 44px (`min-h-11`).
**Not built yet (built when first needed):** Select, Textarea, Checkbox/Radio/Switch, Dialog, Drawer, Dropdown, Tabs, Toast, Table, Badge, Avatar, EmptyState, Skeleton, ErrorState, Sidebar/Top bar, PageHeader.
**RTL rule enforced by test:** `src/test/rtl-guard.test.ts` fails on physical direction classes (`ml-`, `pr-`, `left-`, `text-left`, ...).
