"""Hybrid Arabic/English search: full-text on normalised text plus trigram similarity.

PostgreSQL ships no Arabic stemmer we can rely on across versions, so text is normalised
(alef, ya, ta marbuta, diacritics, tatweel, digits) and indexed with the 'simple' config.
Trigram similarity catches spelling variants and partial words. See ADR 0006.
"""

from typing import Any

from pydantic import BaseModel
from sqlalchemy import delete, func, literal, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.arabic import normalize
from app.core.i18n import Locale
from app.modules.content.models import Article, Programme, Step
from app.modules.search.models import SearchDocument


class SearchHit(BaseModel):
    entity_type: str
    slug: str
    title: str
    summary: str
    score: float


async def index_entity(session: AsyncSession, entity_type: str, entity: Any) -> None:
    """Replace the search rows for one entity. Only published entities are indexed."""
    await session.execute(
        delete(SearchDocument).where(
            SearchDocument.entity_type == entity_type, SearchDocument.entity_id == entity.id
        )
    )
    if entity.status != "published":
        return
    for t in entity.translations:
        if entity_type == "programme":
            title, summary, body = t.name, t.summary, f"{t.details}\n{t.how_to_apply}"
        elif entity_type == "article":
            title, summary, body = t.title, t.summary, t.body_md
        else:
            title, summary, body = t.title, t.purpose, t.how
        session.add(
            SearchDocument(
                entity_type=entity_type,
                entity_id=entity.id,
                slug=entity.slug,
                locale=t.locale,
                title=title,
                summary=summary,
                body=body,
            )
        )


async def reindex_all(session: AsyncSession) -> None:
    await session.execute(delete(SearchDocument))
    for model, kind in ((Programme, "programme"), (Article, "article"), (Step, "step")):
        for e in await session.scalars(select(model).where(model.status == "published")):
            await index_entity(session, kind, e)


async def search(session: AsyncSession, q: str, locale: Locale, limit: int = 20) -> list[SearchHit]:
    nq = normalize(q)[:200]
    if len(nq) < 2:
        return []
    tsq = func.plainto_tsquery("simple", nq)
    # Prefix matching for the last word so "تمو" finds "تمويل".
    words = [w for w in nq.split(" ") if w]
    prefix_q = (
        func.to_tsquery("simple", " & ".join(f"{_escape(w)}:*" for w in words)) if words else tsq
    )
    rank = (
        func.ts_rank(SearchDocument.tsv, tsq) * 2
        + func.ts_rank(SearchDocument.tsv, prefix_q)
        + func.similarity(SearchDocument.norm_title, literal(nq)) * 1.5
        + func.word_similarity(literal(nq), SearchDocument.norm_title)
    ).label("score")
    stmt = (
        select(SearchDocument, rank)
        .where(SearchDocument.locale == locale)
        .where(
            or_(
                SearchDocument.tsv.op("@@")(tsq),
                SearchDocument.tsv.op("@@")(prefix_q),
                SearchDocument.norm_title.op("%")(literal(nq)),
                func.word_similarity(literal(nq), SearchDocument.norm_title) > 0.4,
            )
        )
        .order_by(rank.desc())
        .limit(limit)
    )
    rows = (await session.execute(stmt)).all()
    return [
        SearchHit(
            entity_type=d.entity_type,
            slug=d.slug,
            title=d.title,
            summary=d.summary,
            score=round(float(score), 4),
        )
        for d, score in rows
    ]


def _escape(word: str) -> str:
    # Keep letters and digits only; tsquery operators must never come from user input.
    return "".join(ch for ch in word if ch.isalnum()) or "x"
