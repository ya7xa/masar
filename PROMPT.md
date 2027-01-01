# Master Prompt: Oman SME Platform

**How to use it**

1. Fill in the "Owner decisions" table below. Defaults are given, so you can start without changing anything.
2. Create an empty Git repository and save this file in it as `PROMPT.md`.
3. Tell your coding agent: `Read PROMPT.md. Do Phase 0 only, then stop.`
4. Review each phase, then say: `Phase N approved. Start the next phase.`

Do not ask for the whole platform in one go. The phases exist so that you can catch mistakes while they are cheap.

## Owner decisions

| Decision | Default |
|---|---|
| Who runs the site | Independent private platform, not a government body |
| Working name | Masar / مسار (check the trade name and domain before launch) |
| Hosting | One Linux server located in Oman, with Docker Compose |
| AI assistant | Included, but switched off until Phase 4 passes its tests |
| Payments | None in version 1 |

---

# THE PROMPT STARTS HERE

## 1. Your role

You are the lead engineer on this product, covering architecture, backend, frontend, security and delivery. Make ordinary technical decisions yourself and record them. Ask the owner only when a choice costs money, has legal effect, or is hard to reverse.

## 2. The product

Build a bilingual Arabic and English web platform that helps people in Oman start, fund, run and grow a small business. The US site sba.gov is the reference for **scope** (funding, lender matching, a business guide, contracting help, local assistance). Do not copy its design, text, logo or code.

**The problem:** the information exists, but it is spread across many authorities, banks and portals. An owner has to know which body to ask before they can ask.

**The product idea:** the user describes their situation once. The platform returns a personal, ordered plan: what to do next, where to do it, which documents to prepare, and which funding they may qualify for.

**What it is not:** it does not register companies, issue licences, approve loans or replace any official portal. It prepares the user, then links to the official service.

### Users

| User | Main need |
|---|---|
| Aspiring founder | "I have an idea. What do I do first?" |
| Existing owner | "I need funding" or "What must I renew, and when?" |
| Home-based business or artisan | Simple steps, mostly on a phone, mostly in Arabic |
| Foreign investor | Clear rules in English |
| Programme partner (bank, incubator) | Receive well-prepared enquiries |
| Content editor | Keep facts correct without a developer |

## 3. Oman context

Verified from public sources on 1 January 2027. Re-check each item before publishing it as site content.

- **Riyada** is the Small and Medium Enterprises Development Authority. It issues the Entrepreneurship Card, which gives holders access to benefits from public and private bodies.
- **Oman Business Platform** (business.gov.om, formerly Invest Easy), run by the Ministry of Commerce, Industry and Investment Promotion, handles commercial registration and licensing.
- **Oman Development Bank** works with Riyada on SME loans. Ten commercial and Islamic banks signed an SME cooperation programme with Riyada in April 2026.
- **Theqa** is the national digital identity app, operated by the Ministry of Transport, Communications and Information Technology (MTCIT). The older service is called Tam.
- **Sanad centres** help people complete government e-services in person.
- **Personal Data Protection Law (PDPL):** Royal Decree 6/2022 and Ministerial Decision 34/2024, fully enforceable since 5 February 2026. Royal Decree 68/2026 amended it with effect from 7 September 2026, including new rules on automated decision-making. Many older guides are therefore out of date.

Local conventions:

- Currency is the Omani rial, with 1,000 baisa to the rial. Store money as integer baisa and display three decimals.
- The weekend is Friday and Saturday. Time zone is `Asia/Muscat`.
- Phone numbers are +968 followed by 8 digits.
- There are 11 governorates, each divided into wilayats. Store both as reference data.
- Offer Islamic finance as an equal filter choice, not a footnote.

## 4. Rules you must not break

1. **Never invent facts.** Fees, loan limits, eligibility rules, contacts and statistics need an official source URL and a `last_verified_at` date. If you have no source, leave the field empty and mark it `NEEDS_VERIFICATION`.
2. **Never look official.** Do not use the national emblem, ministry logos, a `.gov.om` style, or wording that implies government endorsement. Show "Independent platform, not a government website" in the header area and footer of every page, in both languages. Remove it only if the owner supplies written authorisation.
3. **Never invent integrations.** Do not guess an API for Theqa, the Oman Business Platform, Riyada or any bank. Write an interface, a mock for development, and a list of what access must be requested.
4. **Never promise an outcome.** Say "you may qualify", show the reasons, and name who makes the decision.
5. **No fake content in production.** No invented testimonials, user counts or partner logos. Demo data must be labelled and blocked from the production environment.
6. **Collect the minimum.** Matching and planning must work without an account. Do not store civil ID numbers or ID copies in version 1.
7. **No secrets in Git**, in images or in logs.

## 5. Features

### Version 1

**A. Guided start.** Up to 8 plain questions, one per screen: stage, sector, governorate, nationality category, funding need, and so on. The result is a personal plan. Every question has a "Why we ask" note and can be skipped.

**B. My plan.** An ordered checklist of steps. Each step shows its purpose, responsible body, documents, official link, source and verification date. Show cost and time only when sourced. Guests keep the plan in their browser; signed-in users save it. Export to PDF in both languages.

**C. Funding finder.** Search and match loans, grants, equity and guarantees.
- Rules are stored as data, not written in code, and evaluated by a deterministic engine.
- Each result is `likely`, `possible` or `unlikely`, with the rules that passed, failed or lack information.
- Filters: amount, purpose, sector, stage, governorate, Islamic or conventional.

**D. Business guide.** Articles grouped as Plan, Launch, Manage, Grow. Each has a short answer first, then detail, sources and the related step or programme.

**E. Help near me.** A directory of support centres, incubators and Sanad centres by governorate, as a list and a map. The list must be fully usable without the map.

**F. Calculators.** Loan repayment, startup cost and break-even. Show the formula and assumptions. Run them in the browser without sending data.

**G. Reminders.** Signed-in users record renewal dates and get email reminders in their language.

**H. Admin.** Editors manage programmes, steps, articles and centres. Workflow: draft, review, published. The reviewer must be a different person from the author. Keep a full version history. Show a queue of items not verified for 90 days.

### Version 2: design for it, do not build it

Partner portal and consented lead sharing, tenders and contracting guide, appointment booking, WhatsApp channel, Theqa sign-in, mobile app.

### What makes it different

- One question flow replaces browsing by government department.
- Every answer explains why.
- Every fact shows its source and its age.
- Arabic is designed first, not translated afterwards.

## 6. Design direction

- **Feel:** calm, confident, modern and Omani. Take inspiration from the country's light, coast, mountains and geometric craft. Avoid stock clichés and generic gradient templates.
- **Start from mobile** at 360 px wide, then expand.
- **Arabic first.** Arabic is the default at `/ar`, English at `/en`. Use CSS logical properties everywhere. Mirror directional icons only. Never concatenate translated strings.
- **Type:** one family or a matched pair with real Arabic support, self-hosted. Body text at least 16 px, with looser line height for Arabic.
- **Home page:** one clear question, one main button and search. Below that, four routes: Start, Fund, Manage, Get help. No carousel.
- **Plain language** in both languages. Explain official terms on first use.
- **States:** design empty, loading, error, offline and no-result states for every screen. A no-result screen always offers a next step.
- **Accessibility:** WCAG 2.2 AA. Full keyboard use, visible focus, labelled fields, reduced motion, 44 px touch targets.
- **Tokens:** define colour, spacing, type and radius once and use them everywhere. Support light and dark.

## 7. Technology

Use the latest stable patch of each tool. Confirm versions from official sources in Phase 0 and pin them.

| Layer | Choice | Reason |
|---|---|---|
| Web | Next.js (App Router), strict TypeScript, Tailwind CSS, accessible headless components, next-intl | Server-rendered pages for search engines and slow phones |
| API | FastAPI, Pydantic v2, SQLAlchemy 2 async, Alembic | Typed, fast, generates OpenAPI |
| Database | PostgreSQL 18 with `pg_trgm`, `unaccent` and `pgvector` | One store for data, search and embeddings |
| Identity | Keycloak using OIDC | Theqa can be added later without rewriting login |
| Jobs | A PostgreSQL-backed queue such as Procrastinate | One less service to run |
| Cache and rate limits | Valkey | Small, simple |
| Files | S3-compatible storage behind an interface | Provider can change |
| Edge | Caddy or Traefik | Automatic TLS |
| Observability | OpenTelemetry, Prometheus, Grafana, Loki | Open and self-hosted |
| CI/CD | GitHub Actions, signed images in a registry | Repeatable releases |
| Packages | `uv` for Python, `pnpm` for web | Fast, locked installs |

**Architecture:** a modular monolith. Do not use microservices, Kubernetes, Kafka or a separate search engine in version 1. Record in an ADR the measurement that would justify each of them.

### Repository

```text
apps/
  web/              Next.js
  api/
    app/
      core/         config, security, database, logging
      modules/      identity, profiles, plans, funding,
                    content, directory, reminders, assistant, audit
      main.py
    migrations/
    tests/
packages/
  api-client/       generated from OpenAPI, never edited by hand
  ui/               tokens and shared components
infra/
  compose/          base, dev and production files
  monitoring/
  backup/
docs/
  adr/  runbooks/  privacy/
```

Each module has `router`, `schemas`, `service`, `repository`, `models`. Routers contain no business logic. A module calls another only through its service.

## 8. Data model

Start from these entities, refine them, and deliver an ER diagram in Phase 0.

- `user`, `business_profile`, `consent_record`
- `governorate`, `wilayat`, `sector`
- `organisation`, `support_centre`
- `programme`, `programme_version`, `eligibility_rule`
- `step`, `step_dependency`, `plan`, `plan_item`
- `article`, `article_version`
- `source` (URL, publisher, date accessed, verifier), linked to every factual record
- `reminder`, `notification`, `audit_event`

Rules:

- UUIDv7 primary keys, `timestamptz` in UTC, foreign keys and check constraints in the database.
- Public text lives in translation tables keyed by `locale`. An item cannot be published until both languages are complete.
- Published versions are immutable. A saved plan records the versions it was built from, so the user can be told when something changes.
- Eligibility rules are JSON validated by a schema: `{field, operator, value, required, explanation_key}`, with `all` and `any` groups. Never use `eval`.
- **Arabic search:** normalise alef forms, ya, ta marbuta, diacritics and tatweel on both the stored text and the query. Combine full-text and trigram ranking. Test with real misspellings.

## 9. API

- Prefix `/api/v1`. Cursor pagination. Errors follow RFC 9457 with a stable `code` and a translated message.
- Main endpoints: `POST /assessments`, `POST /plans`, `GET /plans/{id}`, `POST /funding/matches`, `GET /programmes`, `GET /articles`, `GET /centres`, `GET /search`, `CRUD /reminders`, `/me/export`, `DELETE /me`, `/admin/*`.
- Creation endpoints accept an idempotency key.
- CI fails when the generated client does not match the OpenAPI schema.

## 10. AI assistant (Phase 4)

- Answers only from published platform content, using hybrid retrieval. Every answer links its sources and their verification dates.
- If retrieval is weak, it says it does not know and offers search or a support centre.
- It never decides eligibility. It calls the rules engine and explains the result.
- Treat user text and retrieved text as untrusted. The assistant has read-only tools and no access to other users' data.
- Remove phone numbers, emails and ID-like numbers before any external model call. Sending data outside Oman needs the owner's approval after legal advice.
- Keep the provider behind an interface, with a monthly cost limit and an off switch. The whole site must work with the assistant off.
- Release gate: at least 150 test questions, split between Arabic (including Omani everyday phrasing) and English, including questions that must be refused. At least 95% of answers supported by their cited source, and no invented fees or limits.

## 11. Security and privacy

- Target OWASP ASVS Level 2. Write a threat model in Phase 0.
- OIDC with PKCE through a backend-for-frontend, and sessions in `HttpOnly`, `Secure`, `SameSite` cookies. Never store tokens in browser storage.
- Roles: user, editor, reviewer, admin. MFA is required for every staff role. Check ownership on every object and test it.
- Strict Content Security Policy with nonces, CSRF protection, rate limits and input size limits.
- Audit log for sign-in, role changes, publishing, exports and deletions. It is append-only for the application's database role.
- CI scans dependencies, images, code and secrets. A critical finding blocks release.
- PDPL engineering support: consent records, a processing register, retention periods enforced by jobs, self-service export and deletion, a breach runbook, and a list of every processor with its data location.
- Write `docs/privacy/legal-questions.md` for an Omani lawyer. Include the need for permits, cross-border transfer, breach notification timing, and how the 2026 amendments treat automated matching. Do not declare the product compliant yourself.

## 12. Docker and production

- Multi-stage builds, pinned base images, non-root users, read-only filesystems where possible, health checks, and CPU and memory limits.
- `docker compose up` must give a working development system with labelled demo data.
- In production only the edge proxy is public. The database, cache and Keycloak admin console stay on a private network.
- Run migrations as a separate step before release. Use expand-then-contract changes so that the previous version keeps working.
- Deploy by image digest, with a health check and automatic rollback.
- Backups: continuous WAL archiving plus a nightly full backup, encrypted and held on separate infrastructure. Targets: lose at most 15 minutes of data, restore within 4 hours. Prove it with a timed restore.
- One server is a single point of failure. State this in the runbook, with the steps to move to a standby database and second app server.
- Alerts for downtime, error rate, latency, disk space, certificate expiry, failed jobs and failed backups. Each alert links to a runbook.

## 13. Quality bar

| Area | Requirement |
|---|---|
| Mobile speed, 75th percentile | LCP under 2.5 s, INP under 200 ms, CLS under 0.1 |
| API | p95 under 300 ms for reads at 100 requests per second, excluding AI |
| JavaScript | Under 170 KB compressed on first load of public pages |
| Backend tests | 85% coverage overall, 100% of rule engine branches |
| Integration tests | Run against real PostgreSQL, not SQLite |
| End-to-end tests | Every main journey in Arabic and English, on mobile and desktop |
| Accessibility | No serious automated issues, plus a manual keyboard and screen reader check |
| Visual checks | Screenshots of key pages in RTL and LTR, light and dark |

Until there are real visitors, measure speed with a throttled mobile lab test and label it as a lab result.

## 14. Phases

Stop at the end of each phase and wait for approval.

**Phase 0: Plan.** Product brief, sitemap, ER diagram, threat model, ADRs, pinned versions, risk list, and wireframes for home, guided start, plan and funding result. No application code.

**Phase 1: Foundation.** Repository, containers, CI, database, login, language routing, design tokens and core components. *Gate: a fresh clone runs with one command and CI passes.*

**Phase 2: One complete journey.** Guided start, rules engine, plan and funding results, with at least 5 real, sourced programmes. *Gate: 5 target users try it, at least 4 finish without help, and problems found are fixed.*

**Phase 3: Full version 1.** Guide, directory, calculators, reminders, search, admin workflow and PDF export. *Gate: an editor can publish a programme without a developer.*

**Phase 4: Assistant.** *Gate: section 10 tests pass. If not, launch without it.*

**Phase 5: Launch readiness.** Load test, security review, restore test, accessibility audit, monitoring, runbooks, legal review and Arabic proofreading by a native speaker. *Gate: every item has evidence.*

## 15. How to work

- Before coding in each phase, list the files you will create and the acceptance tests.
- Make small commits using Conventional Commits. Keep the main branch releasable.
- Finish what you start. Do not leave `TODO`, placeholder functions or disabled tests. If something cannot be finished, say so clearly.
- Run the code and tests before reporting. Never claim a check you did not run.
- If these instructions conflict, the order is: section 4 rules, security and privacy, accessibility, then features.

End every phase with this report:

```text
PHASE N REPORT
Built:
Tests run and results:
How to try it:
Decisions made (ADR links):
Not done, and why:
Facts marked NEEDS_VERIFICATION:
Questions for the owner (3 maximum):
```

## 16. First action

Do Phase 0 only. State your assumptions, ask at most 3 questions, produce the Phase 0 documents, then stop.

# THE PROMPT ENDS HERE
