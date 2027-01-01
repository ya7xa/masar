import uuid
from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.models_base import Timestamps, uuid_pk


class Reminder(Base, Timestamps):
    __tablename__ = "reminder"
    __table_args__ = (
        CheckConstraint("remind_days_before BETWEEN 0 AND 90", name="days_before"),
        CheckConstraint("locale IN ('ar','en')", name="locale"),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app_user.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    due_on: Mapped[date] = mapped_column(Date, nullable=False)
    remind_days_before: Mapped[int] = mapped_column(Integer, default=14, nullable=False)
    locale: Mapped[str] = mapped_column(String(2), default="ar", nullable=False)
    sent_for_due_on: Mapped[date | None] = mapped_column(Date)


class Notification(Base):
    """Outbox row. The worker sends pending rows and records the result."""

    __tablename__ = "notification"
    __table_args__ = (CheckConstraint("status IN ('pending','sent','failed')", name="status"),)
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app_user.id", ondelete="CASCADE"), index=True, nullable=False
    )
    reminder_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("reminder.id", ondelete="CASCADE")
    )
    channel: Mapped[str] = mapped_column(String(16), default="email", nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(8), default="pending", nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
