from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.i18n import Locale, get_locale
from app.modules.search.service import SearchHit, search

router = APIRouter(tags=["search"])


@router.get("/search", response_model=list[SearchHit])
async def do_search(
    q: str = Query(min_length=1, max_length=200),
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> list[SearchHit]:
    return await search(session, q, locale)
