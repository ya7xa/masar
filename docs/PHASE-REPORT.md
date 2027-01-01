# PHASE 0–2 REPORT (plus most of Phase 3)

Date: 1 January 2027. Read with `PROMPT.md`.

**Reading taken:** the owner said "develop it" without stopping between phases, so this delivery covers Phase 0 (plan), Phase 1 (foundation) and Phase 2 (one complete journey), and most of Phase 3. The AI assistant (Phase 4) and launch readiness (Phase 5) are not started. The owner decisions table was left on its defaults: working name Masar, independent platform, one server in Oman, no payments, assistant off.

## Built

**Phase 0 plan** (`docs/phase-0`, `docs/adr`): product brief, sitemap, ER diagram, STRIDE threat model, risk list, pinned versions, 8 ADRs.

**Phase 1 foundation**
- Monorepo: FastAPI API (`apps/api`), React 19 / Next.js 16 web (`apps/web`), generated typed client (`packages/api-client`).
- PostgreSQL schema via Alembic: UUIDv7 keys, constraints in the database, translation tables, append-only audit log and content revisions (trigger + grants), Arabic normaliser `masar_normalize` in SQL and Python.
- Auth: API verifies Keycloak JWTs (issuer, audience, expiry, key), roles user/editor/reviewer/admin, MFA required for staff. Keycloak realm with bilingual login, brute-force protection, OTP, login and admin events.
- Arabic-first web: `/ar` default, `/en`, RTL via logical properties, ICU plurals (Arabic dual), self-hosted IBM Plex Sans Arabic, design tokens with light and dark themes, strict CSP with per-request nonces.
- Docker: non-root multi-stage images, Compose for dev and prod (private networks, read-only containers, resource limits, only Caddy public), PostgreSQL 18 + pgvector + WAL-G image.
- CI/CD: lint, types, tests on real PostgreSQL 18, coverage gates, migration drift, API client drift, dependency audits, secret scan, Playwright + axe, Lighthouse lab check, signed images with SBOM and Trivy, deploy by digest with automatic rollback.
- Ops: Prometheus metrics (route templates only), alerts with runbooks (site down, errors, latency, disk, certificates, backups, WAL archiving, worker), Grafana, Loki, nightly backups + continuous WAL, restore drill script.

**Phase 2 journey**
- Guided start: 8 optional questions, one per screen, each with "Why we ask" and Skip; answers stay in the browser.
- Plan: ordered by dependencies (topological sort), each step with purpose, how-to, documents, responsible body, official link, sources and dates, verification flags; tick-off saved in the browser; print/PDF.
- Funding finder: deterministic rules engine; `likely / possible / unlikely` with passed, failed and missing reasons in both languages; never "likely" while criteria are unverified; filters for type, purpose, amount, Islamic finance.
- **10 real programmes, 11 plan steps, 4 guide articles, 9 organisations and 19 sources**, each tied to a published source read on 1 January 2027.

**Phase 3 (partly)**
- Built: business guide, help directory by governorate, three calculators (loan, startup cost, break-even) running only in the browser, Arabic-aware search, about page.
- API only, no screens yet: saved plans, reminders, data export and deletion, the editorial workflow for programmes (reviewer must not be the author, both languages and a source required) and the 90-day stale queue.

## Tests run and results
| Check | Result |
|---|---|
| Backend tests (pytest, real PostgreSQL) | **112 passed** |
| Backend coverage | **92%** overall (gate 85%); rules engine **100%** of lines and branches |
| Ruff lint + format, mypy | Clean |
| Alembic `check` (models vs migrations) | No drift |
| Web ESLint, TypeScript strict, production build | Clean |
| Generated API client vs OpenAPI | No drift |
| Playwright end-to-end (ar + en × mobile + desktop) | **20 passed**, including axe WCAG 2.2 AA (no serious or critical issues), a keyboard skip-link check, a real 404 status |
| Visual screenshots | 36 captured (RTL/LTR, light/dark, mobile/desktop) in `apps/web/screenshots` |
| First-load JavaScript (gzip, lab) | Static pages **175 KB**; interactive pages 190–194 KB. **Over the 170 KB target**: Next.js 16 + React 19 alone are about 172 KB. |
| Compose config (dev and prod) | Valid |

**Not run here:** Docker images were not built and the stack was not started in containers, because this build machine cannot reach Docker Hub. Local tests used PostgreSQL 16; CI is set to PostgreSQL 18. No load test, no Lighthouse run (CI has it), no real-user speed data, no restore drill, no manual screen-reader test.

## How to try it
See `README.md`. Quickest: `cp .env.example infra/compose/.env`, fill in passwords, then `docker compose -f compose.yaml -f compose.dev.yaml up --build` in `infra/compose`, and open http://localhost:3000.

## Decisions made
ADR 0001 modular monolith · 0002 rules as data · 0003 Arabic-first i18n · 0004 Keycloak + BFF · 0005 PostgreSQL-backed worker (instead of Procrastinate) · 0006 Arabic search · 0007 content integrity · 0008 no guessed integrations.

## Not done, and why
- **Web sign-in (BFF login and callback), account screens and admin screens.** The APIs exist and are tested; the screens are Phase 3. Every public journey works without an account, as intended.
- **Editorial workflow for steps, articles and centres.** Programmes only so far; the others are edited through the seed file.
- **Map view** on Help: there are no verified centre locations to show yet, so the list comes first.
- **Server-side PDF export:** the browser's print-to-PDF with a print stylesheet is used for now.
- **Wilayat list:** left empty until loaded from an official list.
- **Retention jobs and Keycloak account removal on delete:** documented as manual runbook steps.
- **Phase 4 assistant and Phase 5 launch checks:** not started.

## Facts marked NEEDS_VERIFICATION
**43 notes** across organisations, programmes and steps; they show in the UI as "still being verified". The main ones:
- Official website addresses for Riyada, the Development Bank, MTCIT, Future Fund Oman, Credit Oman and Bank Muscat.
- Full eligibility criteria and repayment terms for every loan programme. For this reason, no programme can show as "likely" yet.
- Riyada financing range of OMR 15,000–250,000, which comes from an older article.
- Riyada card eligibility conditions and any fee.
- Registration and licence fees; which activities need prior approval.
- Which crowdfunding platforms are licensed, and by whom.
- An official Sanad centre directory.

All seed content is marked as written by `seed:build-team`. **A human editor must review it before launch.**

## Questions for the owner
1. Is the name **Masar / مسار** cleared as a trade name and domain, or should we pick another before building sign-in?
2. Which email provider and backup storage should we use? Both must keep data in Oman unless counsel says otherwise (see `docs/privacy/legal-questions.md`).
3. Should Phase 3 start with **account screens (sign-in, saved plans, reminders)** or **admin screens (editors keeping facts current)**?
