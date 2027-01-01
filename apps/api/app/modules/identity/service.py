import hashlib
import json
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Depends, Header
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.errors import AppError
from app.core.security import Principal, require_principal
from app.modules.identity.models import AppUser, IdempotencyKey


async def current_user(
    principal: Principal = Depends(require_principal),
    session: AsyncSession = Depends(get_session),
) -> AppUser:
    """The signed-in person's row, created on first use. Only sub and email are kept."""
    stmt = (
        insert(AppUser)
        .values(sub=principal.sub, email=principal.email)
        .on_conflict_do_update(index_elements=[AppUser.sub], set_={"email": principal.email})
        .returning(AppUser.id)
    )
    user_id = (await session.execute(stmt)).scalar_one()
    await session.commit()
    user = await session.get(AppUser, user_id)
    assert user is not None
    return user


def _hash(body: Any) -> str:
    return hashlib.sha256(json.dumps(jsonable_encoder(body), sort_keys=True).encode()).hexdigest()


async def idempotent(
    session: AsyncSession,
    user: AppUser,
    key: str | None,
    body: Any,
    create: Callable[[], Awaitable[Any]],
    status_code: int = 201,
) -> JSONResponse:
    """Run `create` once per (user, key). A repeat with the same body replays the response."""
    if key is not None:
        if not (1 <= len(key) <= 128):
            raise AppError(422, "validation_error")
        existing = await session.scalar(
            select(IdempotencyKey).where(
                IdempotencyKey.user_id == user.id, IdempotencyKey.key == key
            )
        )
        if existing is not None:
            if existing.request_hash != _hash(body):
                raise AppError(409, "idempotency_mismatch")
            return JSONResponse(existing.response, status_code=existing.status_code)

    result = jsonable_encoder(await create())
    if key is not None:
        session.add(
            IdempotencyKey(
                user_id=user.id,
                key=key,
                request_hash=_hash(body),
                status_code=status_code,
                response=result,
            )
        )
    await session.commit()
    return JSONResponse(result, status_code=status_code)


IdempotencyHeader = Header(default=None, alias="Idempotency-Key")
