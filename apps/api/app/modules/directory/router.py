import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.db import get_session
from app.core.i18n import Locale, get_locale
from app.modules.content.models import SupportCentre
from app.modules.content.service import pick

router = APIRouter(tags=["directory"])


class CentreOut(BaseModel):
    id: uuid.UUID
    slug: str
    kind: str
    name: str
    address: str
    hours: str
    governorate: str
    wilayat: str | None
    latitude: float | None
    longitude: float | None
    phone: str | None
    website_url: str | None
    is_demo: bool


@router.get("/centres", response_model=list[CentreOut])
async def list_centres(
    governorate: str | None = None,
    kind: str | None = None,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> list[CentreOut]:
    stmt = select(SupportCentre).where(SupportCentre.status == "published")
    if get_settings().environment == "production":
        # Belt and braces: demo rows are never loaded in production, and never served either.
        stmt = stmt.where(SupportCentre.is_demo.is_(False))
    if governorate:
        stmt = stmt.where(SupportCentre.governorate_code == governorate)
    if kind:
        stmt = stmt.where(SupportCentre.kind == kind)
    rows = await session.scalars(stmt.order_by(SupportCentre.governorate_code, SupportCentre.slug))
    out = []
    for c in rows:
        t = pick(c.translations, locale)
        out.append(
            CentreOut(
                id=c.id,
                slug=c.slug,
                kind=c.kind,
                name=t.name,
                address=t.address,
                hours=t.hours,
                governorate=c.governorate_code,
                wilayat=c.wilayat_code,
                latitude=c.latitude,
                longitude=c.longitude,
                phone=c.phone,
                website_url=c.website_url,
                is_demo=c.is_demo,
            )
        )
    return out
