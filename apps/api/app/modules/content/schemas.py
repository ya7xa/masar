import uuid
from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl

from app.modules.plans.schemas import OrganisationRef, SourceOut


class ProgrammeOut(BaseModel):
    id: uuid.UUID
    slug: str
    version: int
    kind: str
    name: str
    summary: str
    details: str
    how_to_apply: str
    organisation: OrganisationRef
    min_amount_baisa: int | None
    max_amount_baisa: int | None
    islamic_option: bool | None
    purposes: list[str]
    stages: list[str]
    official_url: str | None
    rules_verified: bool
    sources: list[SourceOut]
    last_verified_at: date | None
    needs_verification: list[str]


class ArticleListItem(BaseModel):
    slug: str
    category: str
    title: str
    summary: str
    last_verified_at: date | None


class ArticleOut(ArticleListItem):
    body_md: str
    sources: list[SourceOut]
    related_step_slugs: list[str]
    related_programme_slugs: list[str]


class OrganisationOut(OrganisationRef):
    kind: str
    description: str
    sources: list[SourceOut]
    needs_verification: list[str]


class Page[T](BaseModel):
    items: list[T]
    next_cursor: str | None = None


# ---- Admin (editorial) payloads ----


class TranslationIn(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    summary: str = Field(min_length=10, max_length=2000)
    details: str = Field(default="", max_length=20000)
    how_to_apply: str = Field(default="", max_length=5000)


class SourceIn(BaseModel):
    url: HttpUrl
    publisher: str = Field(min_length=2, max_length=255)
    title: str = Field(min_length=2, max_length=500)
    accessed_on: date
    is_official: bool = False


class ProgrammeIn(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=80)
    organisation_slug: str
    kind: Literal["loan", "grant", "equity", "guarantee", "insurance", "crowdfunding", "support"]
    min_amount_baisa: int | None = Field(default=None, ge=0)
    max_amount_baisa: int | None = Field(default=None, ge=0)
    islamic_option: bool | None = None
    purposes: list[str] = Field(default_factory=list, max_length=10)
    stages: list[str] = Field(default_factory=list, max_length=4)
    official_url: HttpUrl | None = None
    rules: dict[str, Any] = Field(default_factory=dict)
    rules_verified: bool = False
    needs_verification: list[str] = Field(default_factory=list, max_length=20)
    translations: dict[Literal["ar", "en"], TranslationIn]
    sources: list[SourceIn] = Field(default_factory=list, max_length=20)
    last_verified_at: date | None = None


class EditorialState(BaseModel):
    id: uuid.UUID
    slug: str
    status: str
    version: int
    author_sub: str | None
    reviewer_sub: str | None


class StaleItem(BaseModel):
    entity_type: str
    slug: str
    last_verified_at: date | None
    days_since_verified: int | None
