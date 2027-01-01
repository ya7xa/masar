"""Deterministic eligibility engine.

Rules are JSON stored with each programme (and each plan step, as `applies_if`):

    {"all": [
        {"field": "owner_status", "op": "eq", "value": "omani", "explain": "omani_owner"},
        {"any": [ ... ]}
    ]}

Every condition evaluates to passed, failed or unknown (the person did not answer). Nothing
is ever executed with eval(). Explanations are keys into EXPLANATIONS so both languages stay
in step and editors cannot publish free text that was never translated.
"""

from dataclasses import dataclass, field
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator

Status = Literal["passed", "failed", "unknown"]
Outcome = Literal["likely", "possible", "unlikely"]

# Fields a rule may read. They mirror plans.schemas.Profile.
PROFILE_FIELDS: frozenset[str] = frozenset(
    {
        "stage",
        "sector",
        "governorate",
        "owner_status",
        "full_time",
        "has_cr",
        "has_riyada_card",
        "funding_need_baisa",
        "funding_purpose",
        "completed_riyada_readiness",
        "prefers_islamic",
        "is_home_based",
    }
)

EXPLANATIONS: dict[str, dict[str, str]] = {
    "omani_owner": {
        "en": "Open to Omani business owners.",
        "ar": "متاح لأصحاب الأعمال العمانيين.",
    },
    "not_foreign_investor": {
        "en": "Aimed at local owners rather than foreign investors.",
        "ar": "موجّه لأصحاب الأعمال المحليين وليس للمستثمرين الأجانب.",
    },
    "needs_riyada_card": {
        "en": "Requires the Riyada Entrepreneurship Card.",
        "ar": "يتطلب بطاقة ريادة.",
    },
    "needs_cr": {
        "en": "Requires a commercial registration.",
        "ar": "يتطلب سجلاً تجارياً.",
    },
    "no_cr_yet": {
        "en": "For people who have not registered a business yet.",
        "ar": "لمن لم يسجّل نشاطاً تجارياً بعد.",
    },
    "has_cr_already": {
        "en": "For people who already have a commercial registration.",
        "ar": "لمن لديه سجل تجاري بالفعل.",
    },
    "no_riyada_card_yet": {
        "en": "For businesses that do not hold the Riyada card yet.",
        "ar": "للمؤسسات التي لا تحمل بطاقة ريادة بعد.",
    },
    "full_time_owner": {
        "en": "Riyada card holders are owners who run the business full time.",
        "ar": "حاملو بطاقة ريادة هم ملاك يديرون مؤسساتهم بدوام كامل.",
    },
    "amount_within_max": {
        "en": "The amount you need is within the programme's upper limit.",
        "ar": "المبلغ الذي تحتاجه ضمن الحد الأعلى للبرنامج.",
    },
    "amount_above_min": {
        "en": "The amount you need meets the programme's minimum.",
        "ar": "المبلغ الذي تحتاجه يبلغ الحد الأدنى للبرنامج.",
    },
    "needs_funding": {
        "en": "Relevant because you said you need funding.",
        "ar": "مناسب لأنك ذكرت أنك تحتاج إلى تمويل.",
    },
    "purpose_contract": {
        "en": "For financing a government or company contract or tender.",
        "ar": "لتمويل عقد أو مناقصة لجهة حكومية أو شركة.",
    },
    "purpose_export_or_trade": {
        "en": "For businesses selling on credit or exporting.",
        "ar": "للمؤسسات التي تبيع بالآجل أو تصدّر.",
    },
    "purpose_working_capital": {
        "en": "For short-term working capital.",
        "ar": "لتمويل رأس المال العامل قصير الأجل.",
    },
    "readiness_programme": {
        "en": "You must first complete Riyada's readiness programme.",
        "ar": "يجب أولاً اجتياز برنامج الجاهزية لدى ريادة.",
    },
    "stage_operating": {
        "en": "For businesses that are already trading.",
        "ar": "للمؤسسات التي تمارس نشاطها بالفعل.",
    },
    "stage_growth_capital": {
        "en": "Equity investors usually look for established or fast-growing firms.",
        "ar": "يبحث المستثمرون عادةً عن مؤسسات قائمة أو سريعة النمو.",
    },
    "resident_or_omani": {
        "en": "For people who live in Oman.",
        "ar": "للمقيمين في سلطنة عمان.",
    },
    "foreign_investor": {
        "en": "For foreign investors setting up in Oman.",
        "ar": "للمستثمرين الأجانب الراغبين في التأسيس في عمان.",
    },
}

Op = Literal["eq", "ne", "in", "not_in", "gte", "lte", "gt", "lt", "is_true", "is_false", "exists"]


class Condition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    field: str
    op: Op
    value: Any = None
    required: bool = True
    explain: str

    @field_validator("field")
    @classmethod
    def _known_field(cls, v: str) -> str:
        if v not in PROFILE_FIELDS:
            raise ValueError(f"unknown profile field: {v}")
        return v

    @field_validator("explain")
    @classmethod
    def _known_explanation(cls, v: str) -> str:
        if v not in EXPLANATIONS:
            raise ValueError(f"unknown explanation key: {v}")
        return v


class AllGroup(BaseModel):
    model_config = ConfigDict(extra="forbid")
    all: list["Node"] = Field(max_length=30)


class AnyGroup(BaseModel):
    model_config = ConfigDict(extra="forbid")
    any: list["Node"] = Field(min_length=1, max_length=30)


Node = Annotated[AllGroup | AnyGroup | Condition, Field(union_mode="left_to_right")]
AllGroup.model_rebuild()
AnyGroup.model_rebuild()
_node_adapter: TypeAdapter[Any] = TypeAdapter(Node)

MAX_DEPTH = 4


def parse_rules(raw: dict[str, Any] | None) -> AllGroup | AnyGroup | Condition:
    """Validate stored JSON. `{}` means 'no conditions'."""
    if not raw:
        return AllGroup(all=[])
    node = _node_adapter.validate_python(raw)
    _check_depth(node, 1)
    return node


def _check_depth(node: Any, depth: int) -> None:
    if depth > MAX_DEPTH:
        raise ValueError("rules are nested too deeply")
    children = getattr(node, "all", None) or getattr(node, "any", None) or []
    for child in children:
        _check_depth(child, depth + 1)


@dataclass
class Check:
    field: str
    op: str
    value: Any
    required: bool
    status: Status
    explain: str


@dataclass
class Evaluation:
    status: Status
    checks: list[Check] = field(default_factory=list)


def _compare(op: str, actual: Any, expected: Any) -> bool:
    match op:
        case "eq":
            return actual == expected
        case "ne":
            return actual != expected
        case "in":
            return actual in (expected or [])
        case "not_in":
            return actual not in (expected or [])
        case "gte":
            return actual >= expected
        case "lte":
            return actual <= expected
        case "gt":
            return actual > expected
        case "lt":
            return actual < expected
        case "is_true":
            return actual is True
        case "is_false":
            return actual is False
        case "exists":
            return True
    raise ValueError(op)  # pragma: no cover - Op literal makes this unreachable


def _eval(node: Any, profile: dict[str, Any], checks: list[Check]) -> Status:
    if isinstance(node, Condition):
        actual = profile.get(node.field)
        if actual is None:
            status: Status = "failed" if node.op == "exists" else "unknown"
        else:
            try:
                status = "passed" if _compare(node.op, actual, node.value) else "failed"
            except TypeError:
                status = "unknown"
        if status == "failed" and not node.required:
            status = "unknown"
        checks.append(Check(node.field, node.op, node.value, node.required, status, node.explain))
        return status

    if isinstance(node, AllGroup):
        results = [_eval(c, profile, checks) for c in node.all]
        if "failed" in results:
            return "failed"
        return "unknown" if "unknown" in results else "passed"

    results = [_eval(c, profile, checks) for c in node.any]
    if "passed" in results:
        return "passed"
    return "failed" if all(r == "failed" for r in results) else "unknown"


def evaluate(rules: Any, profile: dict[str, Any]) -> Evaluation:
    node = rules if isinstance(rules, (AllGroup, AnyGroup, Condition)) else parse_rules(rules)
    checks: list[Check] = []
    status = _eval(node, profile, checks)
    return Evaluation(status=status, checks=checks)


def outcome_for(evaluation: Evaluation, rules_verified: bool) -> Outcome:
    """Map an evaluation to what we tell the person. We never say 'eligible'."""
    if evaluation.status == "failed":
        return "unlikely"
    if evaluation.status == "unknown" or not rules_verified:
        return "possible"
    return "likely"
