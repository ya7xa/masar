import uuid
from heapq import heappop, heappush

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.core.i18n import Locale
from app.modules.content.models import Programme, Step
from app.modules.content.service import org_ref, pick, published_steps, source_out
from app.modules.funding.rules import evaluate, parse_rules
from app.modules.funding.service import MatchRequest, match
from app.modules.identity.models import AppUser
from app.modules.plans.models import Plan, PlanItem
from app.modules.plans.schemas import (
    FundingSummary,
    PlanPreview,
    PlanStepOut,
    Profile,
    SavedPlan,
)

MAX_FUNDING_IN_PLAN = 5


def select_steps(steps: list[Step], profile: Profile) -> list[Step]:
    """Keep steps whose conditions are not failed, then order them so dependencies come first.

    Unanswered questions keep a step in the plan: it is safer to show a step the person can
    skip than to hide one they need.
    """
    answers = profile.model_dump()
    chosen = [s for s in steps if evaluate(parse_rules(s.applies_if), answers).status != "failed"]
    ids = {s.id for s in chosen}
    by_id = {s.id: s for s in chosen}
    deps = {s.id: {d.id for d in s.depends_on if d.id in ids} for s in chosen}
    dependants: dict[uuid.UUID, list[uuid.UUID]] = {s.id: [] for s in chosen}
    for sid, ds in deps.items():
        for d in ds:
            dependants[d].append(sid)

    # Kahn's algorithm, tie-broken by editor-set sort order then slug.
    remaining = {sid: len(ds) for sid, ds in deps.items()}
    heap: list[tuple[int, str, uuid.UUID]] = []
    for sid, n in remaining.items():
        if n == 0:
            s = by_id[sid]
            heappush(heap, (s.sort_order, s.slug, sid))
    ordered: list[Step] = []
    while heap:
        _, _, sid = heappop(heap)
        ordered.append(by_id[sid])
        for nxt in dependants[sid]:
            remaining[nxt] -= 1
            if remaining[nxt] == 0:
                s = by_id[nxt]
                heappush(heap, (s.sort_order, s.slug, nxt))
    if len(ordered) != len(chosen):
        # A cycle got past the editor. Fail loudly rather than drop steps silently.
        raise AppError(409, "conflict", {"reason": "step_dependency_cycle"})
    return ordered


def step_out(s: Step, position: int, locale: Locale, done: bool = False) -> PlanStepOut:
    t = pick(s.translations, locale)
    return PlanStepOut(
        id=s.id,
        slug=s.slug,
        version=s.version,
        stage=s.stage,
        position=position,
        title=t.title,
        purpose=t.purpose,
        how=t.how,
        documents=list(t.documents),
        organisation=org_ref(s.organisation, locale),
        official_url=s.official_url,
        cost_baisa=s.cost_baisa,
        duration_days=s.duration_days,
        depends_on=[d.slug for d in s.depends_on],
        sources=[source_out(x) for x in s.sources],
        last_verified_at=s.last_verified_at,
        needs_verification=list(s.needs_verification),
        done=done,
    )


async def build_preview(session: AsyncSession, profile: Profile, locale: Locale) -> PlanPreview:
    steps = select_steps(await published_steps(session), profile)
    matches = await match(session, MatchRequest(profile=profile), locale)
    funding = [
        FundingSummary(slug=m.programme.slug, name=m.programme.name, outcome=m.outcome)
        for m in matches
        if m.outcome != "unlikely"
    ][:MAX_FUNDING_IN_PLAN]
    generated_from = {f"step:{s.slug}": s.version for s in steps}
    generated_from.update({f"programme:{m.programme.slug}": m.programme.version for m in matches})
    return PlanPreview(
        locale=locale,
        profile=profile,
        steps=[step_out(s, i + 1, locale) for i, s in enumerate(steps)],
        funding=funding,
        generated_from=generated_from,
    )


async def save_plan(session: AsyncSession, user: AppUser, profile: Profile, locale: Locale) -> Plan:
    preview = await build_preview(session, profile, locale)
    plan = Plan(
        user_id=user.id,
        profile=profile.model_dump(exclude_none=True),
        funding_snapshot=[
            {
                "slug": f.slug,
                "outcome": f.outcome,
                "version": preview.generated_from.get(f"programme:{f.slug}", 0),
            }
            for f in preview.funding
        ],
    )
    plan.items = [
        PlanItem(step_id=s.id, step_version=s.version, position=s.position) for s in preview.steps
    ]
    session.add(plan)
    await session.flush()
    return plan


async def load_plan(session: AsyncSession, plan_id: uuid.UUID, user: AppUser) -> Plan:
    plan = await session.get(Plan, plan_id)
    # Same response for "missing" and "not yours" so IDs cannot be probed.
    if plan is None or plan.user_id != user.id:
        raise AppError(404, "not_found")
    return plan


async def saved_plan_out(session: AsyncSession, plan: Plan, locale: Locale) -> SavedPlan:
    step_ids = [i.step_id for i in plan.items]
    steps = {s.id: s for s in await session.scalars(select(Step).where(Step.id.in_(step_ids)))}
    changed = [
        steps[i.step_id].slug
        for i in plan.items
        if i.step_id in steps
        and (steps[i.step_id].version != i.step_version or steps[i.step_id].status != "published")
    ]
    slugs = [f["slug"] for f in plan.funding_snapshot]
    progs = {
        p.slug: p for p in await session.scalars(select(Programme).where(Programme.slug.in_(slugs)))
    }
    funding: list[FundingSummary] = []
    for f in plan.funding_snapshot:
        p = progs.get(f["slug"])
        if p is None:
            continue
        if p.version != f.get("version") or p.status != "published":
            changed.append(f"programme:{p.slug}")
        funding.append(
            FundingSummary(
                slug=p.slug, name=pick(p.translations, locale).name, outcome=f["outcome"]
            )
        )
    profile = Profile.model_validate(plan.profile)
    return SavedPlan(
        id=plan.id,
        locale=locale,
        profile=profile,
        steps=[
            step_out(steps[i.step_id], i.position, locale, i.done)
            for i in plan.items
            if i.step_id in steps
        ],
        funding=funding,
        generated_from={
            f"step:{steps[i.step_id].slug}": i.step_version
            for i in plan.items
            if i.step_id in steps
        },
        outdated=bool(changed),
        changed_steps=changed,
    )
