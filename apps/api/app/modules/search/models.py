import uuid

from sqlalchemy import CheckConstraint, Computed, Index, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import TSVECTOR, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.models_base import uuid_pk


class SearchDocument(Base):
    """Denormalised, published-only text. Rebuilt whenever content is published."""

    __tablename__ = "search_document"
    __table_args__ = (
        UniqueConstraint("entity_type", "entity_id", "locale", name="uq_search_document_entity"),
        CheckConstraint("locale IN ('ar','en')", name="locale"),
        Index("ix_search_document_tsv", "tsv", postgresql_using="gin"),
        Index(
            "ix_search_document_norm_title_trgm",
            "norm_title",
            postgresql_using="gin",
            postgresql_ops={"norm_title": "gin_trgm_ops"},
        ),
    )
    id: Mapped[uuid.UUID] = uuid_pk()
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    locale: Mapped[str] = mapped_column(String(2), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    body: Mapped[str] = mapped_column(Text, default="", nullable=False)
    norm_title: Mapped[str] = mapped_column(
        Text, Computed("masar_normalize(title)", persisted=True)
    )
    tsv: Mapped[str] = mapped_column(
        TSVECTOR,
        Computed(
            "setweight(to_tsvector('simple', masar_normalize(title)), 'A') || "
            "setweight(to_tsvector('simple', masar_normalize(summary)), 'B') || "
            "setweight(to_tsvector('simple', masar_normalize(body)), 'C')",
            persisted=True,
        ),
    )
