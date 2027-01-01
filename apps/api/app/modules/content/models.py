import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.core.models_base import Editorial, Timestamps, editorial_checks, uuid_pk

LOCALE_CHECK = "locale IN ('ar','en')"


class Source(Base, Timestamps):
    """An official or reputable page a fact was taken from."""

    __tablename__ = "source"
    id: Mapped[uuid.UUID] = uuid_pk()
    url: Mapped[str] = mapped_column(String(2048), nullable=False, unique=True)
    publisher: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    accessed_on: Mapped[date] = mapped_column(Date, nullable=False)
    verified_by: Mapped[str] = mapped_column(String(255), nullable=False)
    is_official: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


def _link_table(name: str, left: str) -> Table:
    return Table(
        name,
        Base.metadata,
        Column(
            f"{left}_id",
            UUID(as_uuid=True),
            ForeignKey(f"{left}.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        Column(
            "source_id",
            UUID(as_uuid=True),
            ForeignKey("source.id", ondelete="RESTRICT"),
            primary_key=True,
        ),
    )


programme_source = _link_table("programme_source", "programme")
step_source = _link_table("step_source", "step")
article_source = _link_table("article_source", "article")
organisation_source = _link_table("organisation_source", "organisation")


class Organisation(Base, Editorial):
    __tablename__ = "organisation"
    __table_args__ = (
        *editorial_checks(),
        CheckConstraint(
            "kind IN ('government','bank','fund','insurer','incubator','other')", name="kind"
        ),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    website_url: Mapped[str | None] = mapped_column(String(2048))
    needs_verification: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)
    translations: Mapped[list["OrganisationTranslation"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )
    sources: Mapped[list[Source]] = relationship(secondary=organisation_source, lazy="selectin")


class OrganisationTranslation(Base):
    __tablename__ = "organisation_translation"
    __table_args__ = (CheckConstraint(LOCALE_CHECK, name="locale"),)
    organisation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organisation.id", ondelete="CASCADE"), primary_key=True
    )
    locale: Mapped[str] = mapped_column(String(2), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)


PROGRAMME_KINDS = ("loan", "grant", "equity", "guarantee", "insurance", "crowdfunding", "support")


class Programme(Base, Editorial):
    """A funding or support programme. Eligibility rules are data, not code."""

    __tablename__ = "programme"
    __table_args__ = (
        *editorial_checks(),
        CheckConstraint(
            "kind IN ('loan','grant','equity','guarantee','insurance','crowdfunding','support')",
            name="kind",
        ),
        CheckConstraint("min_amount_baisa IS NULL OR min_amount_baisa >= 0", name="min_amount"),
        CheckConstraint(
            "max_amount_baisa IS NULL OR min_amount_baisa IS NULL "
            "OR max_amount_baisa >= min_amount_baisa",
            name="amount_range",
        ),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    organisation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organisation.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    min_amount_baisa: Mapped[int | None] = mapped_column(BigInteger)
    max_amount_baisa: Mapped[int | None] = mapped_column(BigInteger)
    islamic_option: Mapped[bool | None] = mapped_column(Boolean)
    purposes: Mapped[list[str]] = mapped_column(ARRAY(String(32)), default=list, nullable=False)
    stages: Mapped[list[str]] = mapped_column(ARRAY(String(32)), default=list, nullable=False)
    official_url: Mapped[str | None] = mapped_column(String(2048))
    rules: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    rules_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    needs_verification: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)
    # Proposed change under editorial review. The live row above is untouched until publish.
    pending: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    pending_status: Mapped[str | None] = mapped_column(String(16))
    pending_author_sub: Mapped[str | None] = mapped_column(String(255))

    organisation: Mapped[Organisation] = relationship(lazy="selectin")
    translations: Mapped[list["ProgrammeTranslation"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )
    sources: Mapped[list[Source]] = relationship(secondary=programme_source, lazy="selectin")


class ProgrammeTranslation(Base):
    __tablename__ = "programme_translation"
    __table_args__ = (CheckConstraint(LOCALE_CHECK, name="locale"),)
    programme_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("programme.id", ondelete="CASCADE"), primary_key=True
    )
    locale: Mapped[str] = mapped_column(String(2), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[str] = mapped_column(Text, default="", nullable=False)
    how_to_apply: Mapped[str] = mapped_column(Text, default="", nullable=False)


step_dependency = Table(
    "step_dependency",
    Base.metadata,
    Column(
        "step_id", UUID(as_uuid=True), ForeignKey("step.id", ondelete="CASCADE"), primary_key=True
    ),
    Column(
        "depends_on_id",
        UUID(as_uuid=True),
        ForeignKey("step.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    CheckConstraint("step_id <> depends_on_id", name="ck_step_dependency_not_self"),
)


class Step(Base, Editorial):
    """One action in a personal plan. `applies_if` uses the same rule format as programmes."""

    __tablename__ = "step"
    __table_args__ = (
        *editorial_checks(),
        CheckConstraint("stage IN ('plan','launch','manage','grow')", name="stage"),
        CheckConstraint("cost_baisa IS NULL OR cost_baisa >= 0", name="cost"),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    stage: Mapped[str] = mapped_column(String(16), nullable=False)
    organisation_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("organisation.id", ondelete="RESTRICT"), index=True
    )
    official_url: Mapped[str | None] = mapped_column(String(2048))
    applies_if: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    cost_baisa: Mapped[int | None] = mapped_column(BigInteger)
    duration_days: Mapped[int | None] = mapped_column(Integer)
    related_programme_kind: Mapped[str | None] = mapped_column(String(16))
    needs_verification: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)

    organisation: Mapped[Organisation | None] = relationship(lazy="selectin")
    translations: Mapped[list["StepTranslation"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )
    sources: Mapped[list[Source]] = relationship(secondary=step_source, lazy="selectin")
    depends_on: Mapped[list["Step"]] = relationship(
        secondary=step_dependency,
        primaryjoin="Step.id == step_dependency.c.step_id",
        secondaryjoin="Step.id == step_dependency.c.depends_on_id",
        lazy="selectin",
        join_depth=1,
    )


class StepTranslation(Base):
    __tablename__ = "step_translation"
    __table_args__ = (CheckConstraint(LOCALE_CHECK, name="locale"),)
    step_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("step.id", ondelete="CASCADE"), primary_key=True
    )
    locale: Mapped[str] = mapped_column(String(2), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    how: Mapped[str] = mapped_column(Text, default="", nullable=False)
    documents: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)


class Article(Base, Editorial):
    __tablename__ = "article"
    __table_args__ = (
        *editorial_checks(),
        CheckConstraint("category IN ('plan','launch','manage','grow')", name="category"),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(16), nullable=False)
    related_step_slugs: Mapped[list[str]] = mapped_column(
        ARRAY(String(80)), default=list, nullable=False
    )
    related_programme_slugs: Mapped[list[str]] = mapped_column(
        ARRAY(String(80)), default=list, nullable=False
    )
    translations: Mapped[list["ArticleTranslation"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )
    sources: Mapped[list[Source]] = relationship(secondary=article_source, lazy="selectin")


class ArticleTranslation(Base):
    __tablename__ = "article_translation"
    __table_args__ = (CheckConstraint(LOCALE_CHECK, name="locale"),)
    article_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("article.id", ondelete="CASCADE"), primary_key=True
    )
    locale: Mapped[str] = mapped_column(String(2), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    body_md: Mapped[str] = mapped_column(Text, nullable=False)


class SupportCentre(Base, Editorial):
    __tablename__ = "support_centre"
    __table_args__ = (
        *editorial_checks(),
        CheckConstraint(
            "kind IN ('sanad','incubator','authority_office','bank_branch','other')", name="kind"
        ),
        CheckConstraint("latitude IS NULL OR (latitude BETWEEN 16 AND 27)", name="lat_oman"),
        CheckConstraint("longitude IS NULL OR (longitude BETWEEN 51 AND 60)", name="lng_oman"),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(24), nullable=False)
    organisation_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("organisation.id", ondelete="SET NULL")
    )
    governorate_code: Mapped[str] = mapped_column(
        ForeignKey("governorate.code", ondelete="RESTRICT"), index=True, nullable=False
    )
    wilayat_code: Mapped[str | None] = mapped_column(
        ForeignKey("wilayat.code", ondelete="RESTRICT")
    )
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    phone: Mapped[str | None] = mapped_column(String(32))
    website_url: Mapped[str | None] = mapped_column(String(2048))
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    translations: Mapped[list["SupportCentreTranslation"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )


class SupportCentreTranslation(Base):
    __tablename__ = "support_centre_translation"
    __table_args__ = (CheckConstraint(LOCALE_CHECK, name="locale"),)
    centre_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("support_centre.id", ondelete="CASCADE"), primary_key=True
    )
    locale: Mapped[str] = mapped_column(String(2), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(Text, default="", nullable=False)
    hours: Mapped[str] = mapped_column(Text, default="", nullable=False)


class ContentRevision(Base):
    """Immutable snapshot of every published version. Saved plans point at these."""

    __tablename__ = "content_revision"
    __table_args__ = (
        UniqueConstraint("entity_type", "entity_id", "version", name="uq_content_revision_ver"),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    author_sub: Mapped[str | None] = mapped_column(String(255))
    reviewer_sub: Mapped[str | None] = mapped_column(String(255))
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
