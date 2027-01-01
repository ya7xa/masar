import uuid
from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.ids import uuid7

STATUSES = ("draft", "in_review", "published", "archived")


def uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid7)


def editorial_checks() -> tuple[CheckConstraint, ...]:
    return (
        CheckConstraint("status IN ('draft','in_review','published','archived')", name="status"),
        CheckConstraint("version >= 0", name="version"),
        CheckConstraint(
            "reviewer_sub IS NULL OR author_sub IS NULL OR reviewer_sub <> author_sub",
            name="reviewer_differs",
        ),
    )


class Timestamps:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class Editorial(Timestamps):
    """Fields every editable, publishable record carries."""

    status: Mapped[str] = mapped_column(String(16), default="draft", nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    author_sub: Mapped[str | None] = mapped_column(String(255))
    reviewer_sub: Mapped[str | None] = mapped_column(String(255))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_verified_at: Mapped[date | None] = mapped_column(Date)
