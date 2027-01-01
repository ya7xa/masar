# Sitemap

All public pages exist under `/ar` (default) and `/en`.

| Path | Purpose | Rendering | Status |
|---|---|---|---|
| `/` | Question, main button, four routes, trust | Server | Built |
| `/start` | Guided start: 8 optional questions, one per screen | Server shell + React client | Built |
| `/plan` | Personal ordered plan, tick-off, print/PDF, funding summary | React client (answers stay in browser) | Built |
| `/funding` | Funding finder with filters and reasons | React client | Built |
| `/funding/{slug}` | Programme detail, sources, verification notes | Server | Built |
| `/guide` | Articles grouped Plan / Launch / Manage / Grow | Server | Built |
| `/guide/{slug}` | Short answer first, detail, sources, related | Server | Built |
| `/help` | National bodies; centres by governorate | Server | Built (list; map deferred) |
| `/tools` | Loan, startup cost, break-even calculators | React client, no network | Built |
| `/search?q=` | Arabic-aware search across funding, guide, steps | Server | Built |
| `/about` | Independence, sourcing, privacy, not advice | Server | Built |
| `/account` | Saved plans, reminders, export, delete | — | Phase 3 (API ready) |
| `/admin` | Editorial workflow, stale queue | — | Phase 3 (API ready) |
