"""Editorial workflow for programmes: draft -> in_review -> published.

Edits to a published programme are held in `pending` so the public page never shows
unreviewed text. The reviewer who publishes must be a different person from the author.
"""

from datetime import UTC, date, datetime
from typing import Any

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.core.security import Principal
from app.modules.audit.service import record
from app.modules.content.models import (
    Article,
    ContentRevision,
    Organisation,
    Programme,
    ProgrammeTranslation,
    Source,
    Step,
)
from app.modules.content.schemas import ProgrammeIn, StaleItem
from app.modules.content.service import snapshot
from app.modules.funding.rules import parse_rules
from app.modules.search.service import index_entity


def validate_rules(rules: dict[str, Any]) -> None:
    try:
        parse_rules(rules)
    except (ValidationError, ValueError) as exc:
        raise AppError(422, "validation_error", {"reason": "invalid_rules"}) from exc


async def _source(session: AsyncSession, s: Any, verifier: str) -> Source:
    existing = await session.scalar(select(Source).where(Source.url == str(s.url)))
    if existing:
        return existing
    src = Source(
        url=str(s.url),
        publisher=s.publisher,
        title=s.title,
        accessed_on=s.accessed_on,
        verified_by=verifier,
        is_official=s.is_official,
    )
    session.add(src)
    await session.flush()
    return src


async def apply_payload(
    session: AsyncSession, p: Programme, data: ProgrammeIn, verifier: str
) -> None:
    org = await session.scalar(
        select(Organisation).where(Organisation.slug == data.organisation_slug)
    )
    if org is None:
        raise AppError(422, "validation_error", {"reason": "unknown_organisation"})
    validate_rules(data.rules)
    if (
        data.min_amount_baisa is not None
        and data.max_amount_baisa is not None
        and data.max_amount_baisa < data.min_amount_baisa
    ):
        raise AppError(422, "validation_error", {"reason": "amount_range"})
    p.slug = data.slug
    p.organisation_id = org.id
    p.kind = data.kind
    p.min_amount_baisa = data.min_amount_baisa
    p.max_amount_baisa = data.max_amount_baisa
    p.islamic_option = data.islamic_option
    p.purposes = data.purposes
    p.stages = data.stages
    p.official_url = str(data.official_url) if data.official_url else None
    p.rules = data.rules
    p.rules_verified = data.rules_verified
    p.needs_verification = data.needs_verification
    p.last_verified_at = data.last_verified_at
    by_locale = {t.locale: t for t in p.translations}
    for loc, t in data.translations.items():
        row = by_locale.get(loc)
        if row is None:
            p.translations.append(ProgrammeTranslation(locale=loc, **t.model_dump()))
        else:
            for k, v in t.model_dump().items():
                setattr(row, k, v)
    p.sources = [await _source(session, s, verifier) for s in data.sources]


async def create(session: AsyncSession, data: ProgrammeIn, who: Principal) -> Programme:
    if await session.scalar(select(Programme.id).where(Programme.slug == data.slug)):
        raise AppError(409, "conflict", {"reason": "slug_taken"})
    p = Programme(
        status="draft",
        version=0,
        translations=[],
        sources=[],
        rules={},
        purposes=[],
        stages=[],
        needs_verification=[],
    )
    await apply_payload(session, p, data, who.sub)
    p.author_sub = who.sub
    p.pending = data.model_dump(mode="json")
    p.pending_status = "draft"
    p.pending_author_sub = who.sub
    session.add(p)
    await session.flush()
    await record(session, "programme.create", who.sub, "programme", str(p.id))
    return p


async def get_by_slug(session: AsyncSession, slug: str) -> Programme:
    p = await session.scalar(select(Programme).where(Programme.slug == slug))
    if p is None:
        raise AppError(404, "not_found")
    return p


async def update(session: AsyncSession, slug: str, data: ProgrammeIn, who: Principal) -> Programme:
    p = await get_by_slug(session, slug)
    validate_rules(data.rules)
    if data.slug != slug:
        raise AppError(422, "validation_error", {"reason": "slug_immutable"})
    if p.status == "draft":
        await apply_payload(session, p, data, who.sub)
    p.pending = data.model_dump(mode="json")
    p.pending_status = "draft"
    p.pending_author_sub = who.sub
    await record(session, "programme.edit", who.sub, "programme", str(p.id))
    return p


async def submit(session: AsyncSession, slug: str, who: Principal) -> Programme:
    p = await get_by_slug(session, slug)
    if p.pending_status != "draft":
        raise AppError(409, "conflict", {"reason": "nothing_to_submit"})
    p.pending_status = "in_review"
    if p.status == "draft":
        p.status = "in_review"
    await record(session, "programme.submit", who.sub, "programme", str(p.id))
    return p


async def reject(session: AsyncSession, slug: str, who: Principal) -> Programme:
    p = await get_by_slug(session, slug)
    if p.pending_status != "in_review":
        raise AppError(409, "conflict", {"reason": "not_in_review"})
    p.pending_status = "draft"
    if p.status == "in_review":
        p.status = "draft"
    await record(session, "programme.reject", who.sub, "programme", str(p.id))
    return p


async def publish(session: AsyncSession, slug: str, who: Principal) -> Programme:
    p = await get_by_slug(session, slug)
    if p.pending_status != "in_review" or p.pending is None:
        raise AppError(409, "conflict", {"reason": "not_in_review"})
    if p.pending_author_sub == who.sub:
        raise AppError(409, "reviewer_must_differ")
    data = ProgrammeIn.model_validate(p.pending)
    if set(data.translations) != {"ar", "en"}:
        raise AppError(409, "translation_incomplete")
    if not data.sources:
        raise AppError(409, "source_required")

    await apply_payload(session, p, data, who.sub)
    p.status = "published"
    p.version += 1
    p.author_sub = p.pending_author_sub
    p.reviewer_sub = who.sub
    p.published_at = datetime.now(UTC)
    p.pending = None
    p.pending_status = None
    p.pending_author_sub = None
    await session.flush()
    await session.refresh(p)
    await session.refresh(p, ["translations", "sources", "organisation"])
    session.add(
        ContentRevision(
            entity_type="programme",
            entity_id=p.id,
            version=p.version,
            snapshot=snapshot(p),
            author_sub=p.author_sub,
            reviewer_sub=who.sub,
        )
    )
    await index_entity(session, "programme", p)
    await record(session, "programme.publish", who.sub, "programme", str(p.id), version=p.version)
    return p


async def archive(session: AsyncSession, slug: str, who: Principal) -> Programme:
    p = await get_by_slug(session, slug)
    p.status = "archived"
    await index_entity(session, "programme", p)
    await record(session, "programme.archive", who.sub, "programme", str(p.id))
    return p


async def stale(session: AsyncSession, today: date, after_days: int) -> list[StaleItem]:
    items: list[StaleItem] = []
    models: list[tuple[type[Any], str]] = [
        (Programme, "programme"),
        (Step, "step"),
        (Article, "article"),
        (Organisation, "organisation"),
    ]
    for model, kind in models:
        for e in await session.scalars(select(model).where(model.status == "published")):
            days = (today - e.last_verified_at).days if e.last_verified_at else None
            if days is None or days > after_days:
                items.append(
                    StaleItem(
                        entity_type=kind,
                        slug=e.slug,
                        last_verified_at=e.last_verified_at,
                        days_since_verified=days,
                    )
                )
    items.sort(
        key=lambda i: -(i.days_since_verified if i.days_since_verified is not None else 10**6)
    )
    return items
