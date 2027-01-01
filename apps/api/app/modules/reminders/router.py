import uuid
from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.errors import AppError
from app.modules.identity.models import AppUser
from app.modules.identity.service import IdempotencyHeader, current_user, idempotent
from app.modules.reminders.models import Reminder

router = APIRouter(tags=["reminders"])


class ReminderIn(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    due_on: date
    remind_days_before: int = Field(default=14, ge=0, le=90)


class ReminderOut(ReminderIn):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID


async def _own(session: AsyncSession, rid: uuid.UUID, user: AppUser) -> Reminder:
    r = await session.get(Reminder, rid)
    if r is None or r.user_id != user.id:
        raise AppError(404, "not_found")
    return r


@router.get("/reminders", response_model=list[ReminderOut])
async def list_reminders(
    user: AppUser = Depends(current_user), session: AsyncSession = Depends(get_session)
) -> list[Reminder]:
    rows = await session.scalars(
        select(Reminder).where(Reminder.user_id == user.id).order_by(Reminder.due_on)
    )
    return list(rows)


@router.post("/reminders", response_model=ReminderOut, status_code=201)
async def create_reminder(
    body: ReminderIn,
    idempotency_key: str | None = IdempotencyHeader,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
):  # noqa: ANN201
    async def _create() -> ReminderOut:
        r = Reminder(user_id=user.id, locale=user.locale, **body.model_dump())
        session.add(r)
        await session.flush()
        return ReminderOut.model_validate(r)

    return await idempotent(session, user, idempotency_key, body, _create)


@router.put("/reminders/{rid}", response_model=ReminderOut)
async def update_reminder(
    rid: uuid.UUID,
    body: ReminderIn,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
) -> Reminder:
    r = await _own(session, rid, user)
    for k, v in body.model_dump().items():
        setattr(r, k, v)
    r.sent_for_due_on = None
    await session.commit()
    return r


@router.delete("/reminders/{rid}", status_code=204)
async def delete_reminder(
    rid: uuid.UUID,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    r = await _own(session, rid, user)
    await session.delete(r)
    await session.commit()
