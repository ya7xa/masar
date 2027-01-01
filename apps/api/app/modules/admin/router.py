from datetime import date
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.db import get_session
from app.core.security import Principal, require_role
from app.modules.admin import service
from app.modules.content.models import Programme
from app.modules.content.schemas import EditorialState, ProgrammeIn, StaleItem

router = APIRouter(prefix="/admin", tags=["admin"])

editor = require_role("editor")
reviewer = require_role("reviewer")
admin = require_role("admin")


def _state(p: Programme) -> EditorialState:
    return EditorialState(
        id=p.id,
        slug=p.slug,
        status=p.status,
        version=p.version,
        author_sub=p.pending_author_sub or p.author_sub,
        reviewer_sub=p.reviewer_sub,
    )


@router.get("/programmes")
async def list_all(
    _: Principal = Depends(editor), session: AsyncSession = Depends(get_session)
) -> list[dict[str, Any]]:
    rows = await session.scalars(select(Programme).order_by(Programme.slug))
    return [{**_state(p).model_dump(mode="json"), "pending_status": p.pending_status} for p in rows]


@router.post("/programmes", response_model=EditorialState, status_code=201)
async def create(
    body: ProgrammeIn,
    who: Principal = Depends(editor),
    session: AsyncSession = Depends(get_session),
) -> EditorialState:
    p = await service.create(session, body, who)
    await session.commit()
    return _state(p)


@router.put("/programmes/{slug}", response_model=EditorialState)
async def update(
    slug: str,
    body: ProgrammeIn,
    who: Principal = Depends(editor),
    session: AsyncSession = Depends(get_session),
) -> EditorialState:
    p = await service.update(session, slug, body, who)
    await session.commit()
    return _state(p)


@router.post("/programmes/{slug}/submit", response_model=EditorialState)
async def submit(
    slug: str, who: Principal = Depends(editor), session: AsyncSession = Depends(get_session)
) -> EditorialState:
    p = await service.submit(session, slug, who)
    await session.commit()
    return _state(p)


@router.post("/programmes/{slug}/reject", response_model=EditorialState)
async def reject(
    slug: str, who: Principal = Depends(reviewer), session: AsyncSession = Depends(get_session)
) -> EditorialState:
    p = await service.reject(session, slug, who)
    await session.commit()
    return _state(p)


@router.post("/programmes/{slug}/publish", response_model=EditorialState)
async def publish(
    slug: str, who: Principal = Depends(reviewer), session: AsyncSession = Depends(get_session)
) -> EditorialState:
    p = await service.publish(session, slug, who)
    await session.commit()
    return _state(p)


@router.post("/programmes/{slug}/archive", response_model=EditorialState)
async def archive(
    slug: str, who: Principal = Depends(admin), session: AsyncSession = Depends(get_session)
) -> EditorialState:
    p = await service.archive(session, slug, who)
    await session.commit()
    return _state(p)


@router.get("/stale", response_model=list[StaleItem])
async def stale(
    _: Principal = Depends(editor), session: AsyncSession = Depends(get_session)
) -> list[StaleItem]:
    return await service.stale(session, date.today(), get_settings().stale_after_days)
