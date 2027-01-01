import uuid
from typing import Any

from sqlalchemy import Boolean, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.core.models_base import Timestamps, uuid_pk


class Plan(Base, Timestamps):
    """A saved plan. Guests never create one: their plan lives in their browser."""

    __tablename__ = "plan"
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("app_user.id", ondelete="CASCADE"), index=True, nullable=False
    )
    profile: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    # [{"programme_id": ..., "version": n, "outcome": "likely"}, ...]
    funding_snapshot: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    items: Mapped[list["PlanItem"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="PlanItem.position"
    )


class PlanItem(Base):
    __tablename__ = "plan_item"
    __table_args__ = (UniqueConstraint("plan_id", "step_id", name="uq_plan_item_step"),)
    id: Mapped[uuid.UUID] = uuid_pk()
    plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("plan.id", ondelete="CASCADE"), index=True, nullable=False
    )
    step_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("step.id", ondelete="RESTRICT"), nullable=False
    )
    step_version: Mapped[int] = mapped_column(Integer, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
