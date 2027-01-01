import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.errors import AppError
from app.core.i18n import Locale, get_locale
from app.modules.audit.service import record
from app.modules.identity.models import AppUser
from app.modules.identity.service import IdempotencyHeader, current_user, idempotent
from app.modules.plans.models import Plan
from app.modules.plans.schemas import PlanItemUpdate, PlanPreview, Profile, SavedPlan
from app.modules.plans.service import build_preview, load_plan, save_plan, saved_plan_out

router = APIRouter(tags=["plans"])


@router.post("/assessments", response_model=PlanPreview)
async def assess(
    profile: Profile,
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> PlanPreview:
    """Build a personal plan from the guided-start answers. Stateless: nothing is stored."""
    return await build_preview(session, profile, locale)


@router.post("/plans", response_model=SavedPlan, status_code=201)
async def create_plan(
    profile: Profile,
    idempotency_key: str | None = IdempotencyHeader,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
):  # noqa: ANN201 - returns a replayable JSONResponse
    async def _create() -> SavedPlan:
        plan = await save_plan(session, user, profile, locale)
        await record(session, "plan.create", user.sub, "plan", str(plan.id))
        return await saved_plan_out(session, plan, locale)

    return await idempotent(session, user, idempotency_key, profile, _create)


@router.get("/plans", response_model=list[uuid.UUID])
async def list_plans(
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
) -> list[uuid.UUID]:
    rows = await session.scalars(
        select(Plan.id).where(Plan.user_id == user.id).order_by(Plan.created_at.desc())
    )
    return list(rows)


@router.get("/plans/{plan_id}", response_model=SavedPlan)
async def get_plan(
    plan_id: uuid.UUID,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> SavedPlan:
    plan = await load_plan(session, plan_id, user)
    return await saved_plan_out(session, plan, locale)


@router.patch("/plans/{plan_id}/items/{step_slug}", response_model=SavedPlan)
async def update_item(
    plan_id: uuid.UUID,
    step_slug: str,
    body: PlanItemUpdate,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
    locale: Locale = Depends(get_locale),
) -> SavedPlan:
    plan = await load_plan(session, plan_id, user)
    out = await saved_plan_out(session, plan, locale)
    slug_to_id = {s.slug: s.id for s in out.steps}
    target = slug_to_id.get(step_slug)
    item = next((i for i in plan.items if i.step_id == target), None)
    if item is None:
        raise AppError(404, "not_found")
    item.done = body.done
    await session.commit()
    return await saved_plan_out(session, plan, locale)


@router.delete("/plans/{plan_id}", status_code=204)
async def delete_plan(
    plan_id: uuid.UUID,
    user: AppUser = Depends(current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    plan = await load_plan(session, plan_id, user)
    await session.delete(plan)
    await record(session, "plan.delete", user.sub, "plan", str(plan_id))
    await session.commit()
