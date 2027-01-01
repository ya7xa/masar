# Pinned versions (checked 1 January 2027)

| Component | Version | Notes |
|---|---|---|
| Python | 3.13 | Tested locally on 3.13.18. 3.14 is available; move after dependency check. |
| FastAPI | 0.170.x | |
| Pydantic | 2.14 | |
| SQLAlchemy | 2.1.x (async, asyncpg 0.32) | |
| Alembic | 1.20 | |
| PostgreSQL | 18 (image `pgvector/pgvector:pg18`) | Local tests ran on PostgreSQL 16 because the build machine could not pull images; CI runs 18. 18.7 was the latest patch in November 2026. |
| Keycloak | 26.4 | |
| Valkey | 8 | |
| Node.js | 22 LTS | |
| Next.js | 16.5.3 (App Router, Turbopack) | Uses `proxy.ts` (the renamed middleware). |
| React | 19.3 | |
| TypeScript | 5.9.3 | TypeScript 7 (native) is out; Next.js compatibility not yet confirmed. |
| next-intl | 4.17 | |
| Tailwind CSS | 4.3 | |
| Playwright | 1.66 | |
| Caddy | 2.10 | |
| uv / pnpm | 0.9 / 10.28 | |

Lock files (`uv.lock`, `pnpm-lock.yaml`) are committed. Pin container images by digest in CI (Renovate).
