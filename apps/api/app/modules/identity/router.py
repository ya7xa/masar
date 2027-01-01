from datetime import UTC, datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.modules.audit.service import record
from app.modules.identity.models import AppUser, BusinessProfile, ConsentRecord
from app.modules.identity.service import current_user
from app.modules.plans.models import Plan
from app.modules.plans.schemas import Profile
from app.modules.reminders.models import Reminder

router = APIRouter(tags=["me"])

CONSENT_TEXT_VERSION = 1


class MeOut(BaseModel):
    email: str | None
    locale: str
    profile: Profile | None


class MeUpdate(BaseModel):
    locale: Literal["ar", "en"] | None = None
    profile: Profile | None = None


class ConsentIn(BaseModel):
    purpose: Literal["reminder_emails", "share_with_partner"]
    granted: bool


@router.get("/me", response_model=MeOut)
async def me(
    user: AppUser = Depends(current_user), session: AsyncSession = Depends(get_session)
) -> MeOut:
    bp = await session.scalar(select(BusinessProfile).where(BusinessProfile.user_id == user.id))
    return MeOut(
        email=user.email,
        locale=user.locale,
        profile=Profile.model_validate(bp.answers) if bp else None,
    )


@router.patch("/me", response_model=MeOut)
async def update_me(
    body: MeUpdate,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
) -> MeOut:
    if body.locale:
        user.locale = body.locale
    if body.profile is not None:
        bp = await session.scalar(select(BusinessProfile).where(BusinessProfile.user_id == user.id))
        answers = body.profile.model_dump(exclude_none=True)
        if bp is None:
            session.add(BusinessProfile(user_id=user.id, answers=answers))
        else:
            bp.answers = answers
    await session.commit()
    return await me(user, session)


@router.post("/me/consents", status_code=201)
async def give_consent(
    body: ConsentIn,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    session.add(
        ConsentRecord(
            user_id=user.id,
            purpose=body.purpose,
            granted=body.granted,
            text_version=CONSENT_TEXT_VERSION,
        )
    )
    await record(session, "consent.change", user.sub, "consent", body.purpose, granted=body.granted)
    await session.commit()
    return {"purpose": body.purpose, "granted": body.granted}


@router.get("/me/export")
async def export_me(
    user: AppUser = Depends(current_user), session: AsyncSession = Depends(get_session)
) -> dict[str, Any]:
    """Everything we hold about the signed-in person, as JSON (PDPL data subject access)."""
    bp = await session.scalar(select(BusinessProfile).where(BusinessProfile.user_id == user.id))
    consents = await session.scalars(select(ConsentRecord).where(ConsentRecord.user_id == user.id))
    plans = await session.scalars(select(Plan).where(Plan.user_id == user.id))
    reminders = await session.scalars(select(Reminder).where(Reminder.user_id == user.id))
    await record(session, "me.export", user.sub, "app_user", str(user.id))
    await session.commit()
    return jsonable_encoder(
        {
            "exported_at": datetime.now(UTC),
            "account": {"email": user.email, "locale": user.locale, "created_at": user.created_at},
            "business_profile": bp.answers if bp else None,
            "consents": [
                {
                    "purpose": c.purpose,
                    "granted": c.granted,
                    "at": c.created_at,
                    "text_version": c.text_version,
                }
                for c in consents
            ],
            "plans": [
                {
                    "id": p.id,
                    "created_at": p.created_at,
                    "profile": p.profile,
                    "items": [{"step_id": i.step_id, "done": i.done} for i in p.items],
                }
                for p in plans
            ],
            "reminders": [
                {"title": r.title, "due_on": r.due_on, "remind_days_before": r.remind_days_before}
                for r in reminders
            ],
        }
    )


@router.delete("/me", status_code=204)
async def delete_me(
    user: AppUser = Depends(current_user), session: AsyncSession = Depends(get_session)
) -> None:
    """Deletes the account and, by cascade, profile, plans, reminders and consents.

    The audit row keeps only the opaque subject ID, never the email. The identity provider
    account is removed separately (see docs/runbooks/account-deletion.md).
    """
    await record(session, "me.delete", user.sub, "app_user", str(user.id))
    await session.delete(user)
    await session.commit()
