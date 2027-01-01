from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.errors import AppError
from app.core.i18n import Locale, get_locale
from app.modules.content.models import Programme
from app.modules.content.schemas import Page, ProgrammeOut
from app.modules.content.service import programme_out, published_programmes
from app.modules.funding.service import MatchFilters, MatchRequest, ProgrammeMatch, match

router = APIRouter(tags=["funding"])


@router.get("/programmes", response_model=Page[ProgrammeOut])
async def list_programmes(
    kind: str | None = None,
    islamic_only: bool = False,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> Page[ProgrammeOut]:
    f = MatchFilters(kinds=[kind] if kind else [], islamic_only=islamic_only)
    items = [
        programme_out(p, locale)
        for p in await published_programmes(session)
        if (not f.kinds or p.kind in f.kinds) and (not islamic_only or p.islamic_option)
    ]
    return Page(items=items)


@router.get("/programmes/{slug}", response_model=ProgrammeOut)
async def get_programme(
    slug: str,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> ProgrammeOut:
    p = await session.scalar(
        select(Programme).where(Programme.slug == slug, Programme.status == "published")
    )
    if p is None:
        raise AppError(404, "not_found")
    return programme_out(p, locale)


@router.post("/funding/matches", response_model=list[ProgrammeMatch])
async def funding_matches(
    body: MatchRequest,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> list[ProgrammeMatch]:
    """Stateless: nothing about the person is stored."""
    return await match(session, body, locale)
