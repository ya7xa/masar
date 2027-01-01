"""Load reference data and seed content. Idempotent: records are matched by slug or code.

uv run python -m seed.load            # reference data and sourced content
uv run python -m seed.load --demo     # also labelled demo centres (refused in production)
"""

import argparse
import asyncio
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

import app.models  # noqa: F401
from app.core.config import get_settings
from app.core.db import dispose_engine, get_sessionmaker
from app.modules.content.models import (
    Article,
    ArticleTranslation,
    ContentRevision,
    Organisation,
    OrganisationTranslation,
    Programme,
    ProgrammeTranslation,
    Source,
    Step,
    StepTranslation,
    SupportCentre,
    SupportCentreTranslation,
)
from app.modules.content.service import snapshot
from app.modules.funding.rules import parse_rules
from app.modules.reference.models import Governorate, Sector
from app.modules.search.service import reindex_all
from seed.articles import ARTICLES
from seed.data import (
    GOVERNORATES,
    ORGANISATIONS,
    PROGRAMMES,
    SECTORS,
    SEED_AUTHOR,
    SOURCES,
    STEPS,
    VERIFIED_ON,
)

DEMO_CENTRES = [
    {
        "slug": "demo-centre-muscat",
        "governorate": "muscat",
        "kind": "sanad",
        "lat": 23.5880,
        "lng": 58.3829,
        "ar": ("مركز تجريبي (بيانات مثال)", "عنوان تجريبي، مسقط", "بيانات تجريبية"),
        "en": ("Demo centre (example data)", "Example address, Muscat", "Example data"),
    },
    {
        "slug": "demo-incubator-dhofar",
        "governorate": "dhofar",
        "kind": "incubator",
        "lat": 17.0194,
        "lng": 54.0897,
        "ar": ("حاضنة تجريبية (بيانات مثال)", "عنوان تجريبي، صلالة", "بيانات تجريبية"),
        "en": ("Demo incubator (example data)", "Example address, Salalah", "Example data"),
    },
]


async def _sources(session: AsyncSession) -> dict[str, Source]:
    out: dict[str, Source] = {}
    for key, s in SOURCES.items():
        row = await session.scalar(select(Source).where(Source.url == s["url"]))
        if row is None:
            row = Source(
                url=s["url"],
                publisher=s["publisher"],
                title=s["title"],
                accessed_on=VERIFIED_ON,
                verified_by=SEED_AUTHOR,
                is_official=s["is_official"],
            )
            session.add(row)
        out[key] = row
    await session.flush()
    return out


def _publish_fields(row: Any) -> None:
    row.status = "published"
    row.version = max(row.version or 0, 1)
    row.author_sub = SEED_AUTHOR
    row.last_verified_at = VERIFIED_ON
    if row.published_at is None:
        row.published_at = datetime.now(UTC)


async def _reference(session: AsyncSession) -> None:
    for i, (code, ar, en) in enumerate(GOVERNORATES):
        await session.execute(
            insert(Governorate)
            .values(code=code, name_ar=ar, name_en=en, sort_order=i)
            .on_conflict_do_update(
                index_elements=["code"], set_={"name_ar": ar, "name_en": en, "sort_order": i}
            )
        )
    for i, (code, ar, en) in enumerate(SECTORS):
        await session.execute(
            insert(Sector)
            .values(code=code, name_ar=ar, name_en=en, sort_order=i)
            .on_conflict_do_update(
                index_elements=["code"], set_={"name_ar": ar, "name_en": en, "sort_order": i}
            )
        )


async def _organisations(session: AsyncSession, src: dict[str, Source]) -> dict[str, Organisation]:
    out: dict[str, Organisation] = {}
    for o in ORGANISATIONS:
        row = await session.scalar(select(Organisation).where(Organisation.slug == o["slug"]))
        if row is None:
            row = Organisation(slug=o["slug"], translations=[], sources=[], version=0)
            session.add(row)
        row.kind = o["kind"]
        row.website_url = o["website_url"]
        row.needs_verification = o["needs_verification"]
        row.sources = [src[k] for k in o["sources"]]
        row.translations = [
            OrganisationTranslation(locale=loc, name=o[loc][0], description=o[loc][1])
            for loc in ("ar", "en")
        ]
        _publish_fields(row)
        out[o["slug"]] = row
    await session.flush()
    return out


async def _programmes(
    session: AsyncSession, src: dict[str, Source], orgs: dict[str, Organisation]
) -> None:
    for p in PROGRAMMES:
        parse_rules(p["rules"])  # fail fast on a bad rule
        row = await session.scalar(select(Programme).where(Programme.slug == p["slug"]))
        if row is None:
            row = Programme(slug=p["slug"], translations=[], sources=[], version=0)
            session.add(row)
        row.organisation_id = orgs[p["organisation"]].id
        row.kind = p["kind"]
        row.min_amount_baisa = p["min"]
        row.max_amount_baisa = p["max"]
        row.islamic_option = p["islamic"]
        row.purposes = p["purposes"]
        row.stages = p["stages"]
        row.official_url = p["official_url"]
        row.rules = p["rules"]
        row.rules_verified = p["rules_verified"]
        row.needs_verification = p["needs_verification"]
        row.sources = [src[k] for k in p["sources"]]
        row.translations = [ProgrammeTranslation(locale=loc, **p[loc]) for loc in ("ar", "en")]
        _publish_fields(row)
    await session.flush()


async def _steps(
    session: AsyncSession, src: dict[str, Source], orgs: dict[str, Organisation]
) -> None:
    rows: dict[str, Step] = {}
    for s in STEPS:
        parse_rules(s["applies_if"])
        row = await session.scalar(select(Step).where(Step.slug == s["slug"]))
        if row is None:
            row = Step(slug=s["slug"], translations=[], sources=[], depends_on=[], version=0)
            session.add(row)
        row.stage = s["stage"]
        row.organisation_id = orgs[s["organisation"]].id if s["organisation"] else None
        row.official_url = s["official_url"]
        row.sort_order = s["sort"]
        row.applies_if = s["applies_if"]
        row.related_programme_kind = s.get("related_programme_kind")
        row.needs_verification = s["needs_verification"]
        row.sources = [src[k] for k in s["sources"]]
        row.translations = [
            StepTranslation(
                locale=loc,
                title=s[loc]["title"],
                purpose=s[loc]["purpose"],
                how=s[loc]["how"],
                documents=s[loc]["documents"],
            )
            for loc in ("ar", "en")
        ]
        _publish_fields(row)
        rows[s["slug"]] = row
    await session.flush()
    for s in STEPS:
        rows[s["slug"]].depends_on = [rows[d] for d in s["depends_on"]]
    await session.flush()


async def _articles(session: AsyncSession, src: dict[str, Source]) -> None:
    for a in ARTICLES:
        row = await session.scalar(select(Article).where(Article.slug == a["slug"]))
        if row is None:
            row = Article(slug=a["slug"], translations=[], sources=[], version=0)
            session.add(row)
        row.category = a["category"]
        row.related_step_slugs = a["related_steps"]
        row.related_programme_slugs = a["related_programmes"]
        row.sources = [src[k] for k in a["sources"]]
        row.translations = [
            ArticleTranslation(
                locale=loc, title=a[loc]["title"], summary=a[loc]["summary"], body_md=a[loc]["body"]
            )
            for loc in ("ar", "en")
        ]
        _publish_fields(row)
    await session.flush()


async def _demo_centres(session: AsyncSession) -> None:
    for c in DEMO_CENTRES:
        row = await session.scalar(select(SupportCentre).where(SupportCentre.slug == c["slug"]))
        if row is None:
            row = SupportCentre(slug=c["slug"], translations=[], version=0)
            session.add(row)
        row.kind = c["kind"]
        row.governorate_code = c["governorate"]
        row.latitude = c["lat"]
        row.longitude = c["lng"]
        row.is_demo = True
        row.translations = [
            SupportCentreTranslation(locale=loc, name=c[loc][0], address=c[loc][1], hours=c[loc][2])
            for loc in ("ar", "en")
        ]
        _publish_fields(row)


async def _revisions(session: AsyncSession) -> None:
    """Record version 1 of everything seeded, once."""
    for model, kind in (
        (Programme, "programme"),
        (Step, "step"),
        (Article, "article"),
        (Organisation, "organisation"),
    ):
        for e in await session.scalars(select(model).where(model.status == "published")):
            exists = await session.scalar(
                select(ContentRevision.id).where(
                    ContentRevision.entity_type == kind,
                    ContentRevision.entity_id == e.id,
                    ContentRevision.version == e.version,
                )
            )
            if not exists:
                session.add(
                    ContentRevision(
                        entity_type=kind,
                        entity_id=e.id,
                        version=e.version,
                        snapshot=snapshot(e),
                        author_sub=SEED_AUTHOR,
                    )
                )


async def load(session: AsyncSession, demo: bool = False) -> None:
    if demo and get_settings().environment == "production":
        raise SystemExit("Refusing to load demo data in production.")
    await _reference(session)
    src = await _sources(session)
    orgs = await _organisations(session, src)
    await _programmes(session, src, orgs)
    await _steps(session, src, orgs)
    await _articles(session, src)
    if demo:
        await _demo_centres(session)
    await session.flush()
    await _revisions(session)
    await reindex_all(session)
    await session.commit()


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="also load labelled demo centres")
    args = parser.parse_args()
    demo = args.demo or get_settings().load_demo_data
    async with get_sessionmaker()() as session:
        await load(session, demo=demo)
    await dispose_engine()
    print("Seed complete." + (" Demo centres included." if demo else ""))


if __name__ == "__main__":
    asyncio.run(main())
