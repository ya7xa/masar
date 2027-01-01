from typing import Any, Protocol, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.i18n import Locale
from app.modules.content.models import (
    Article,
    Organisation,
    Programme,
    Source,
    Step,
)
from app.modules.content.schemas import (
    ArticleListItem,
    ArticleOut,
    OrganisationOut,
    ProgrammeOut,
)
from app.modules.plans.schemas import OrganisationRef, SourceOut


class _HasLocale(Protocol):
    locale: str


T = TypeVar("T", bound=_HasLocale)


def pick[T: _HasLocale](translations: list[T], locale: Locale) -> T:
    """Translation for the locale. Published items always have both (enforced on publish)."""
    by_locale = {t.locale: t for t in translations}
    if locale in by_locale:
        return by_locale[locale]
    other = "en" if locale == "ar" else "ar"
    return by_locale[other]


def source_out(s: Source) -> SourceOut:
    return SourceOut(
        url=s.url,
        publisher=s.publisher,
        title=s.title,
        accessed_on=s.accessed_on,
        is_official=s.is_official,
    )


def org_ref(o: Organisation | None, locale: Locale) -> OrganisationRef | None:
    if o is None:
        return None
    return OrganisationRef(
        slug=o.slug, name=pick(o.translations, locale).name, website_url=o.website_url
    )


def programme_out(p: Programme, locale: Locale) -> ProgrammeOut:
    t = pick(p.translations, locale)
    org = org_ref(p.organisation, locale)
    assert org is not None
    return ProgrammeOut(
        id=p.id,
        slug=p.slug,
        version=p.version,
        kind=p.kind,
        name=t.name,
        summary=t.summary,
        details=t.details,
        how_to_apply=t.how_to_apply,
        organisation=org,
        min_amount_baisa=p.min_amount_baisa,
        max_amount_baisa=p.max_amount_baisa,
        islamic_option=p.islamic_option,
        purposes=list(p.purposes),
        stages=list(p.stages),
        official_url=p.official_url,
        rules_verified=p.rules_verified,
        sources=[source_out(s) for s in p.sources],
        last_verified_at=p.last_verified_at,
        needs_verification=list(p.needs_verification),
    )


def article_item(a: Article, locale: Locale) -> ArticleListItem:
    t = pick(a.translations, locale)
    return ArticleListItem(
        slug=a.slug,
        category=a.category,
        title=t.title,
        summary=t.summary,
        last_verified_at=a.last_verified_at,
    )


def article_out(a: Article, locale: Locale) -> ArticleOut:
    t = pick(a.translations, locale)
    return ArticleOut(
        **article_item(a, locale).model_dump(),
        body_md=t.body_md,
        sources=[source_out(s) for s in a.sources],
        related_step_slugs=list(a.related_step_slugs),
        related_programme_slugs=list(a.related_programme_slugs),
    )


def organisation_out(o: Organisation, locale: Locale) -> OrganisationOut:
    t = pick(o.translations, locale)
    return OrganisationOut(
        slug=o.slug,
        name=t.name,
        website_url=o.website_url,
        kind=o.kind,
        description=t.description,
        sources=[source_out(s) for s in o.sources],
        needs_verification=list(o.needs_verification),
    )


async def published_programmes(session: AsyncSession) -> list[Programme]:
    rows = await session.scalars(
        select(Programme).where(Programme.status == "published").order_by(Programme.slug)
    )
    return list(rows)


async def published_steps(session: AsyncSession) -> list[Step]:
    rows = await session.scalars(
        select(Step).where(Step.status == "published").order_by(Step.sort_order, Step.slug)
    )
    return list(rows)


async def published_articles(session: AsyncSession, category: str | None) -> list[Article]:
    stmt = select(Article).where(Article.status == "published")
    if category:
        stmt = stmt.where(Article.category == category)
    rows = await session.scalars(stmt.order_by(Article.category, Article.slug))
    return list(rows)


def snapshot(entity: Any) -> dict[str, Any]:
    """JSON snapshot of a published record and its translations, for content_revision."""
    data: dict[str, Any] = {}
    for col in entity.__table__.columns:
        val = getattr(entity, col.key)
        data[col.key] = (
            val.isoformat()
            if hasattr(val, "isoformat")
            else (str(val) if col.key.endswith("id") and val is not None else val)
        )
    data["translations"] = {
        t.locale: {
            c.key: getattr(t, c.key)
            for c in t.__table__.columns
            if c.key not in {"locale"} and not c.key.endswith("_id")
        }
        for t in getattr(entity, "translations", [])
    }
    data["sources"] = [s.url for s in getattr(entity, "sources", [])]
    return data
