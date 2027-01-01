from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.i18n import Locale, get_locale
from app.modules.reference.models import Governorate, Sector, Wilayat

router = APIRouter(tags=["reference"])


class RefItem(BaseModel):
    code: str
    name: str


class GovernorateOut(RefItem):
    wilayats: list[RefItem]


@router.get("/governorates", response_model=list[GovernorateOut])
async def governorates(
    response: Response,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> list[GovernorateOut]:
    response.headers["Cache-Control"] = "public, max-age=3600"
    govs = await session.scalars(select(Governorate).order_by(Governorate.sort_order))
    wils = list(await session.scalars(select(Wilayat).order_by(Wilayat.name_en)))
    name = "name_ar" if locale == "ar" else "name_en"
    return [
        GovernorateOut(
            code=g.code,
            name=getattr(g, name),
            wilayats=[
                RefItem(code=w.code, name=getattr(w, name))
                for w in wils
                if w.governorate_code == g.code
            ],
        )
        for g in govs
    ]


@router.get("/sectors", response_model=list[RefItem])
async def sectors(
    response: Response,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> list[RefItem]:
    response.headers["Cache-Control"] = "public, max-age=3600"
    rows = await session.scalars(select(Sector).order_by(Sector.sort_order))
    name = "name_ar" if locale == "ar" else "name_en"
    return [RefItem(code=s.code, name=getattr(s, name)) for s in rows]
