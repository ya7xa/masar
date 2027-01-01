import uuid
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Stage = Literal["idea", "starting", "operating", "growing"]
OwnerStatus = Literal["omani", "resident", "foreign_investor"]
Purpose = Literal[
    "start", "working_capital", "equipment", "expansion", "contract", "export", "none"
]
Outcome = Literal["likely", "possible", "unlikely"]


class Profile(BaseModel):
    """Answers from the guided start. Every answer is optional: people can skip any question."""

    model_config = ConfigDict(extra="forbid")

    stage: Stage | None = None
    sector: str | None = Field(default=None, max_length=48)
    governorate: str | None = Field(default=None, max_length=32)
    owner_status: OwnerStatus | None = None
    full_time: bool | None = None
    has_cr: bool | None = None
    has_riyada_card: bool | None = None
    is_home_based: bool | None = None
    # Integer baisa (1 OMR = 1000 baisa). Upper bound is a sanity limit, not a policy.
    funding_need_baisa: int | None = Field(default=None, ge=0, le=100_000_000_000)
    funding_purpose: Purpose | None = None
    completed_riyada_readiness: bool | None = None
    prefers_islamic: bool | None = None


class SourceOut(BaseModel):
    url: str
    publisher: str
    title: str
    accessed_on: date
    is_official: bool


class OrganisationRef(BaseModel):
    slug: str
    name: str
    website_url: str | None


class PlanStepOut(BaseModel):
    id: uuid.UUID
    slug: str
    version: int
    stage: str
    position: int
    title: str
    purpose: str
    how: str
    documents: list[str]
    organisation: OrganisationRef | None
    official_url: str | None
    cost_baisa: int | None
    duration_days: int | None
    depends_on: list[str]
    sources: list[SourceOut]
    last_verified_at: date | None
    needs_verification: list[str]
    done: bool = False


class FundingSummary(BaseModel):
    slug: str
    name: str
    outcome: Outcome


class PlanPreview(BaseModel):
    locale: str
    profile: Profile
    steps: list[PlanStepOut]
    funding: list[FundingSummary]
    generated_from: dict[str, int]


class SavedPlan(PlanPreview):
    id: uuid.UUID
    outdated: bool
    changed_steps: list[str]


class PlanItemUpdate(BaseModel):
    done: bool
