from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.i18n import Locale
from app.modules.content.models import Programme
from app.modules.content.schemas import ProgrammeOut
from app.modules.content.service import programme_out, published_programmes
from app.modules.funding.rules import EXPLANATIONS, Outcome, evaluate, outcome_for, parse_rules
from app.modules.plans.schemas import Profile

OUTCOME_ORDER = {"likely": 0, "possible": 1, "unlikely": 2}


class MatchFilters(BaseModel):
    kinds: list[str] = Field(default_factory=list, max_length=7)
    purpose: str | None = None
    islamic_only: bool = False
    include_unlikely: bool = True


class MatchRequest(BaseModel):
    profile: Profile = Field(default_factory=Profile)
    filters: MatchFilters = Field(default_factory=MatchFilters)


class CheckOut(BaseModel):
    field: str
    status: Literal["passed", "failed", "unknown"]
    required: bool
    explanation: str


class ProgrammeMatch(BaseModel):
    programme: ProgrammeOut
    outcome: Outcome
    passed: list[CheckOut]
    failed: list[CheckOut]
    missing: list[CheckOut]
    notes: list[str]
    decided_by: str


NOTES = {
    "criteria_unverified": {
        "en": "We have not yet confirmed the full eligibility criteria from an official "
        "source. Check with the provider before applying.",
        "ar": "لم نتحقق بعد من شروط الأهلية كاملةً من مصدر رسمي. "
        "تواصل مع الجهة المقدّمة قبل التقديم.",
    },
    "needs_verification": {
        "en": "Some details on this programme are still being verified.",
        "ar": "بعض تفاصيل هذا البرنامج ما زالت قيد التحقق.",
    },
}


def effective_rules(p: Programme) -> dict[str, Any]:
    """Stored rules plus the amount limits, which live in their own columns."""
    conditions: list[dict[str, Any]] = []
    if p.rules:
        conditions.append(p.rules)
    if p.max_amount_baisa is not None:
        conditions.append(
            {
                "field": "funding_need_baisa",
                "op": "lte",
                "value": p.max_amount_baisa,
                "required": True,
                "explain": "amount_within_max",
            }
        )
    if p.min_amount_baisa is not None:
        conditions.append(
            {
                "field": "funding_need_baisa",
                "op": "gte",
                "value": p.min_amount_baisa,
                "required": True,
                "explain": "amount_above_min",
            }
        )
    return {"all": conditions}


def match_one(p: Programme, profile: Profile, locale: Locale) -> ProgrammeMatch:
    answers = profile.model_dump()
    ev = evaluate(parse_rules(effective_rules(p)), answers)
    outcome = outcome_for(ev, p.rules_verified)

    def out(c: Any) -> CheckOut:
        return CheckOut(
            field=c.field,
            status=c.status,
            required=c.required,
            explanation=EXPLANATIONS[c.explain][locale],
        )

    notes: list[str] = []
    if not p.rules_verified:
        notes.append(NOTES["criteria_unverified"][locale])
    if p.needs_verification:
        notes.append(NOTES["needs_verification"][locale])

    prog = programme_out(p, locale)
    return ProgrammeMatch(
        programme=prog,
        outcome=outcome,
        passed=[out(c) for c in ev.checks if c.status == "passed"],
        failed=[out(c) for c in ev.checks if c.status == "failed"],
        missing=[out(c) for c in ev.checks if c.status == "unknown"],
        notes=notes,
        decided_by=prog.organisation.name,
    )


def _passes_filters(p: Programme, f: MatchFilters) -> bool:
    if f.kinds and p.kind not in f.kinds:
        return False
    if f.purpose and p.purposes and f.purpose not in p.purposes:
        return False
    return not (f.islamic_only and p.islamic_option is not True)


async def match(session: AsyncSession, req: MatchRequest, locale: Locale) -> list[ProgrammeMatch]:
    programmes = [p for p in await published_programmes(session) if _passes_filters(p, req.filters)]
    results = [match_one(p, req.profile, locale) for p in programmes]
    if not req.filters.include_unlikely:
        results = [r for r in results if r.outcome != "unlikely"]
    results.sort(key=lambda r: (OUTCOME_ORDER[r.outcome], len(r.missing), r.programme.name))
    return results
