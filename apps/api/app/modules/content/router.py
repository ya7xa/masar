from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.errors import AppError
from app.core.i18n import Locale, get_locale
from app.modules.content.models import Article, Organisation
from app.modules.content.schemas import ArticleListItem, ArticleOut, OrganisationOut, Page
from app.modules.content.service import (
    article_item,
    article_out,
    organisation_out,
    published_articles,
)

router = APIRouter(tags=["content"])


@router.get("/articles", response_model=Page[ArticleListItem])
async def list_articles(
    category: Literal["plan", "launch", "manage", "grow"] | None = None,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> Page[ArticleListItem]:
    articles = await published_articles(session, category)
    return Page(items=[article_item(a, locale) for a in articles])


@router.get("/articles/{slug}", response_model=ArticleOut)
async def get_article(
    slug: str,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> ArticleOut:
    a = await session.scalar(
        select(Article).where(Article.slug == slug, Article.status == "published")
    )
    if a is None:
        raise AppError(404, "not_found")
    return article_out(a, locale)


@router.get("/organisations", response_model=list[OrganisationOut])
async def list_organisations(
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> list[OrganisationOut]:
    rows = await session.scalars(
        select(Organisation).where(Organisation.status == "published").order_by(Organisation.slug)
    )
    return [organisation_out(o, locale) for o in rows]
