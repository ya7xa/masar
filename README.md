# Masar (مسار)

A bilingual (Arabic-first) platform that helps people in Oman start, fund, run and grow a small business. Answer up to eight questions and get an ordered, personal plan: what to do next, where, what to prepare, and which funding may fit, with the reasons. Every fact shows its source and when it was last checked.

**Independent platform, not a government website.** Masar prepares people and links to official services; it never registers companies, issues licences or approves loans.

## Stack
| Layer | Technology |
|---|---|
| Web | React 19 + Next.js 16 (App Router, server rendering), strict TypeScript, Tailwind CSS 4, next-intl |
| API | FastAPI, Pydantic 2, SQLAlchemy 2 (async), Alembic |
| Data | PostgreSQL 18 (+ pg_trgm, unaccent, pgvector), Valkey |
| Identity | Keycloak (OIDC); API verifies JWTs, staff need MFA |
| Ops | Docker Compose, Caddy (TLS), Prometheus, Alertmanager, Grafana, Loki, WAL-G backups |
| CI/CD | GitHub Actions, signed images (cosign), Trivy, gitleaks, deploy by digest with rollback |

## Run it locally with Docker
```bash
cp .env.example infra/compose/.env        # fill in the passwords
cd infra/compose
docker compose -f compose.yaml -f compose.dev.yaml up --build
```
Open http://localhost:3000 (Arabic) or http://localhost:3000/en. API docs: http://localhost:8000/api/docs. Keycloak: http://localhost:8080.

## Run it without Docker
```bash
# API (needs PostgreSQL with a database "masar")
cd apps/api
uv sync
export MASAR_DATABASE_URL=postgresql+asyncpg://masar:masar@localhost:5432/masar
uv run alembic upgrade head && uv run python -m seed.load --demo
uv run uvicorn app.main:app --reload --port 8000

# Web
pnpm install
pnpm dev:web        # http://localhost:3000
```

## Checks
```bash
cd apps/api && uv run ruff check . && uv run mypy app --ignore-missing-imports && uv run pytest --cov
pnpm --filter @masar/web lint && pnpm --filter @masar/web typecheck && pnpm --filter @masar/web build
CHROME_PATH=/usr/bin/google-chrome pnpm --filter @masar/web test:e2e   # needs API + web running
pnpm gen:api        # regenerate the typed client after API changes (CI fails on drift)
```

## Layout
```
apps/api        FastAPI: app/core, app/modules/*, migrations, seed (sourced content), tests
apps/web        Next.js: src/app/[locale]/*, src/components, messages/{ar,en}.json, e2e
packages/api-client   Types generated from the API's OpenAPI schema + typed fetch client
infra           compose, postgres image, keycloak realm, caddy, monitoring, backup, deploy
docs            phase-0 plan, ADRs, runbooks, privacy, PHASE-REPORT.md
```

Start with `docs/PHASE-REPORT.md` for what is built, what is not, and what needs verifying.
