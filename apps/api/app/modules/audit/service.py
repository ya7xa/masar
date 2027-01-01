from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.models import AuditEvent


async def record(
    session: AsyncSession,
    action: str,
    actor_sub: str | None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    **details: Any,
) -> None:
    """Add an audit row to the caller's transaction, so it commits or rolls back with it."""
    session.add(
        AuditEvent(
            action=action,
            actor_sub=actor_sub,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
        )
    )
