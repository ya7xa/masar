"""Least-privilege grants for the runtime database role. Run after every migration.

The schema belongs to the migration role. The runtime role (MASAR_APP_DB_ROLE) may read and
write application tables, but may only INSERT and SELECT on audit_event and content_revision,
so even a compromised API cannot rewrite history. Triggers enforce the same rule in depth.
"""

import asyncio
import os
import re

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

APPEND_ONLY = ("audit_event", "content_revision")


async def main() -> None:
    role = os.environ.get("MASAR_APP_DB_ROLE", "")
    url = os.environ.get("MASAR_MIGRATIONS_DATABASE_URL", "")
    if not role or not url:
        print("MASAR_APP_DB_ROLE or MASAR_MIGRATIONS_DATABASE_URL not set; skipping grants.")
        return
    if not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", role):
        raise SystemExit("invalid role name")
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        await conn.execute(text(f"GRANT USAGE ON SCHEMA public TO {role}"))
        await conn.execute(
            text(f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {role}")
        )
        await conn.execute(text(f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {role}"))
        for table in APPEND_ONLY:
            await conn.execute(text(f"REVOKE UPDATE, DELETE, TRUNCATE ON {table} FROM {role}"))
        await conn.execute(text(f"REVOKE ALL ON alembic_version FROM {role}"))
        await conn.execute(text(f"GRANT SELECT ON alembic_version TO {role}"))
    await engine.dispose()
    print(f"Grants applied for {role}.")


if __name__ == "__main__":
    asyncio.run(main())
