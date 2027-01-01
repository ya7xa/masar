"""initial

Revision ID: 0001
Revises:
Create Date: 2027-01-01 18:10:16.059645
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.core.arabic import SQL_FUNCTION

IMMUTABLE_TRIGGER = """
CREATE OR REPLACE FUNCTION masar_forbid_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION '% is append-only', TG_TABLE_NAME USING ERRCODE = 'insufficient_privilege';
END;
$$;
"""

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Extensions are created by the superuser in infra/compose/initdb; these are no-ops then.
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
    op.execute(SQL_FUNCTION)
    op.execute(IMMUTABLE_TRIGGER)
    op.create_table(
        "app_user",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("sub", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=True),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("locale IN ('ar','en')", name=op.f("ck_app_user_locale")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_app_user")),
        sa.UniqueConstraint("sub", name=op.f("uq_app_user_sub")),
    )
    op.create_table(
        "article",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=16), nullable=False),
        sa.Column("related_step_slugs", postgresql.ARRAY(sa.String(length=80)), nullable=False),
        sa.Column(
            "related_programme_slugs", postgresql.ARRAY(sa.String(length=80)), nullable=False
        ),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("author_sub", sa.String(length=255), nullable=True),
        sa.Column("reviewer_sub", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_verified_at", sa.Date(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "category IN ('plan','launch','manage','grow')", name=op.f("ck_article_category")
        ),
        sa.CheckConstraint(
            "status IN ('draft','in_review','published','archived')", name=op.f("ck_article_status")
        ),
        sa.CheckConstraint(
            "reviewer_sub IS NULL OR author_sub IS NULL OR reviewer_sub <> author_sub",
            name=op.f("ck_article_reviewer_differs"),
        ),
        sa.CheckConstraint("version >= 0", name=op.f("ck_article_version")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_article")),
        sa.UniqueConstraint("slug", name=op.f("uq_article_slug")),
    )
    op.create_table(
        "audit_event",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column(
            "at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.Column("actor_sub", sa.String(length=255), nullable=True),
        sa.Column("action", sa.String(length=64), nullable=False),
        sa.Column("entity_type", sa.String(length=32), nullable=True),
        sa.Column("entity_id", sa.String(length=64), nullable=True),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_audit_event")),
    )
    op.create_index(op.f("ix_audit_event_actor_sub"), "audit_event", ["actor_sub"], unique=False)
    op.create_index(op.f("ix_audit_event_at"), "audit_event", ["at"], unique=False)
    op.create_table(
        "content_revision",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("entity_type", sa.String(length=32), nullable=False),
        sa.Column("entity_id", sa.UUID(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("author_sub", sa.String(length=255), nullable=True),
        sa.Column("reviewer_sub", sa.String(length=255), nullable=True),
        sa.Column(
            "published_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_content_revision")),
        sa.UniqueConstraint("entity_type", "entity_id", "version", name="uq_content_revision_ver"),
    )
    op.create_index(
        op.f("ix_content_revision_entity_id"), "content_revision", ["entity_id"], unique=False
    )
    op.create_table(
        "governorate",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("name_ar", sa.String(length=120), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("code", name=op.f("pk_governorate")),
    )
    op.create_table(
        "organisation",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("website_url", sa.String(length=2048), nullable=True),
        sa.Column("needs_verification", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("author_sub", sa.String(length=255), nullable=True),
        sa.Column("reviewer_sub", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_verified_at", sa.Date(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "kind IN ('government','bank','fund','insurer','incubator','other')",
            name=op.f("ck_organisation_kind"),
        ),
        sa.CheckConstraint(
            "status IN ('draft','in_review','published','archived')",
            name=op.f("ck_organisation_status"),
        ),
        sa.CheckConstraint(
            "reviewer_sub IS NULL OR author_sub IS NULL OR reviewer_sub <> author_sub",
            name=op.f("ck_organisation_reviewer_differs"),
        ),
        sa.CheckConstraint("version >= 0", name=op.f("ck_organisation_version")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_organisation")),
        sa.UniqueConstraint("slug", name=op.f("uq_organisation_slug")),
    )
    op.create_table(
        "search_document",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("entity_type", sa.String(length=32), nullable=False),
        sa.Column("entity_id", sa.UUID(), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column(
            "norm_title",
            sa.Text(),
            sa.Computed("masar_normalize(title)", persisted=True),
            nullable=False,
        ),
        sa.Column(
            "tsv",
            postgresql.TSVECTOR(),
            sa.Computed(
                "setweight(to_tsvector('simple', masar_normalize(title)), 'A') || setweight(to_tsvector('simple', masar_normalize(summary)), 'B') || setweight(to_tsvector('simple', masar_normalize(body)), 'C')",
                persisted=True,
            ),
            nullable=False,
        ),
        sa.CheckConstraint("locale IN ('ar','en')", name=op.f("ck_search_document_locale")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_search_document")),
        sa.UniqueConstraint("entity_type", "entity_id", "locale", name="uq_search_document_entity"),
    )
    op.create_index(
        "ix_search_document_norm_title_trgm",
        "search_document",
        ["norm_title"],
        unique=False,
        postgresql_using="gin",
        postgresql_ops={"norm_title": "gin_trgm_ops"},
    )
    op.create_index(
        "ix_search_document_tsv", "search_document", ["tsv"], unique=False, postgresql_using="gin"
    )
    op.create_table(
        "sector",
        sa.Column("code", sa.String(length=48), nullable=False),
        sa.Column("name_ar", sa.String(length=120), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("code", name=op.f("pk_sector")),
    )
    op.create_table(
        "source",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("publisher", sa.String(length=255), nullable=False),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("accessed_on", sa.Date(), nullable=False),
        sa.Column("verified_by", sa.String(length=255), nullable=False),
        sa.Column("is_official", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_source")),
        sa.UniqueConstraint("url", name=op.f("uq_source_url")),
    )
    op.create_table(
        "article_source",
        sa.Column("article_id", sa.UUID(), nullable=False),
        sa.Column("source_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(
            ["article_id"],
            ["article.id"],
            name=op.f("fk_article_source_article_id_article"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["source.id"],
            name=op.f("fk_article_source_source_id_source"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("article_id", "source_id", name=op.f("pk_article_source")),
    )
    op.create_table(
        "article_translation",
        sa.Column("article_id", sa.UUID(), nullable=False),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("body_md", sa.Text(), nullable=False),
        sa.CheckConstraint("locale IN ('ar','en')", name=op.f("ck_article_translation_locale")),
        sa.ForeignKeyConstraint(
            ["article_id"],
            ["article.id"],
            name=op.f("fk_article_translation_article_id_article"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("article_id", "locale", name=op.f("pk_article_translation")),
    )
    op.create_table(
        "business_profile",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("answers", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["app_user.id"],
            name=op.f("fk_business_profile_user_id_app_user"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_business_profile")),
        sa.UniqueConstraint("user_id", name=op.f("uq_business_profile_user_id")),
    )
    op.create_table(
        "consent_record",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("purpose", sa.String(length=64), nullable=False),
        sa.Column("granted", sa.Boolean(), nullable=False),
        sa.Column("text_version", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["app_user.id"],
            name=op.f("fk_consent_record_user_id_app_user"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_consent_record")),
    )
    op.create_index(op.f("ix_consent_record_user_id"), "consent_record", ["user_id"], unique=False)
    op.create_table(
        "idempotency_key",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("key", sa.String(length=128), nullable=False),
        sa.Column("request_hash", sa.String(length=64), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=False),
        sa.Column("response", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["app_user.id"],
            name=op.f("fk_idempotency_key_user_id_app_user"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "key", name=op.f("pk_idempotency_key")),
    )
    op.create_table(
        "organisation_source",
        sa.Column("organisation_id", sa.UUID(), nullable=False),
        sa.Column("source_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organisation_id"],
            ["organisation.id"],
            name=op.f("fk_organisation_source_organisation_id_organisation"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["source.id"],
            name=op.f("fk_organisation_source_source_id_source"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint(
            "organisation_id", "source_id", name=op.f("pk_organisation_source")
        ),
    )
    op.create_table(
        "organisation_translation",
        sa.Column("organisation_id", sa.UUID(), nullable=False),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "locale IN ('ar','en')", name=op.f("ck_organisation_translation_locale")
        ),
        sa.ForeignKeyConstraint(
            ["organisation_id"],
            ["organisation.id"],
            name=op.f("fk_organisation_translation_organisation_id_organisation"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "organisation_id", "locale", name=op.f("pk_organisation_translation")
        ),
    )
    op.create_table(
        "plan",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("profile", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("funding_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["app_user.id"], name=op.f("fk_plan_user_id_app_user"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_plan")),
    )
    op.create_index(op.f("ix_plan_user_id"), "plan", ["user_id"], unique=False)
    op.create_table(
        "programme",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("organisation_id", sa.UUID(), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("min_amount_baisa", sa.BigInteger(), nullable=True),
        sa.Column("max_amount_baisa", sa.BigInteger(), nullable=True),
        sa.Column("islamic_option", sa.Boolean(), nullable=True),
        sa.Column("purposes", postgresql.ARRAY(sa.String(length=32)), nullable=False),
        sa.Column("stages", postgresql.ARRAY(sa.String(length=32)), nullable=False),
        sa.Column("official_url", sa.String(length=2048), nullable=True),
        sa.Column("rules", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("rules_verified", sa.Boolean(), nullable=False),
        sa.Column("needs_verification", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("pending", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("pending_status", sa.String(length=16), nullable=True),
        sa.Column("pending_author_sub", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("author_sub", sa.String(length=255), nullable=True),
        sa.Column("reviewer_sub", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_verified_at", sa.Date(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "kind IN ('loan','grant','equity','guarantee','insurance','crowdfunding','support')",
            name=op.f("ck_programme_kind"),
        ),
        sa.CheckConstraint(
            "status IN ('draft','in_review','published','archived')",
            name=op.f("ck_programme_status"),
        ),
        sa.CheckConstraint(
            "max_amount_baisa IS NULL OR min_amount_baisa IS NULL OR max_amount_baisa >= min_amount_baisa",
            name=op.f("ck_programme_amount_range"),
        ),
        sa.CheckConstraint(
            "min_amount_baisa IS NULL OR min_amount_baisa >= 0",
            name=op.f("ck_programme_min_amount"),
        ),
        sa.CheckConstraint(
            "reviewer_sub IS NULL OR author_sub IS NULL OR reviewer_sub <> author_sub",
            name=op.f("ck_programme_reviewer_differs"),
        ),
        sa.CheckConstraint("version >= 0", name=op.f("ck_programme_version")),
        sa.ForeignKeyConstraint(
            ["organisation_id"],
            ["organisation.id"],
            name=op.f("fk_programme_organisation_id_organisation"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_programme")),
        sa.UniqueConstraint("slug", name=op.f("uq_programme_slug")),
    )
    op.create_index(
        op.f("ix_programme_organisation_id"), "programme", ["organisation_id"], unique=False
    )
    op.create_table(
        "reminder",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("due_on", sa.Date(), nullable=False),
        sa.Column("remind_days_before", sa.Integer(), nullable=False),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("sent_for_due_on", sa.Date(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("locale IN ('ar','en')", name=op.f("ck_reminder_locale")),
        sa.CheckConstraint(
            "remind_days_before BETWEEN 0 AND 90", name=op.f("ck_reminder_days_before")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["app_user.id"],
            name=op.f("fk_reminder_user_id_app_user"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_reminder")),
    )
    op.create_index(op.f("ix_reminder_user_id"), "reminder", ["user_id"], unique=False)
    op.create_table(
        "step",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("stage", sa.String(length=16), nullable=False),
        sa.Column("organisation_id", sa.UUID(), nullable=True),
        sa.Column("official_url", sa.String(length=2048), nullable=True),
        sa.Column("applies_if", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("cost_baisa", sa.BigInteger(), nullable=True),
        sa.Column("duration_days", sa.Integer(), nullable=True),
        sa.Column("related_programme_kind", sa.String(length=16), nullable=True),
        sa.Column("needs_verification", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("author_sub", sa.String(length=255), nullable=True),
        sa.Column("reviewer_sub", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_verified_at", sa.Date(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "stage IN ('plan','launch','manage','grow')", name=op.f("ck_step_stage")
        ),
        sa.CheckConstraint(
            "status IN ('draft','in_review','published','archived')", name=op.f("ck_step_status")
        ),
        sa.CheckConstraint("cost_baisa IS NULL OR cost_baisa >= 0", name=op.f("ck_step_cost")),
        sa.CheckConstraint(
            "reviewer_sub IS NULL OR author_sub IS NULL OR reviewer_sub <> author_sub",
            name=op.f("ck_step_reviewer_differs"),
        ),
        sa.CheckConstraint("version >= 0", name=op.f("ck_step_version")),
        sa.ForeignKeyConstraint(
            ["organisation_id"],
            ["organisation.id"],
            name=op.f("fk_step_organisation_id_organisation"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_step")),
        sa.UniqueConstraint("slug", name=op.f("uq_step_slug")),
    )
    op.create_index(op.f("ix_step_organisation_id"), "step", ["organisation_id"], unique=False)
    op.create_table(
        "wilayat",
        sa.Column("code", sa.String(length=48), nullable=False),
        sa.Column("governorate_code", sa.String(length=32), nullable=False),
        sa.Column("name_ar", sa.String(length=120), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.ForeignKeyConstraint(
            ["governorate_code"],
            ["governorate.code"],
            name=op.f("fk_wilayat_governorate_code_governorate"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("code", name=op.f("pk_wilayat")),
    )
    op.create_index(
        op.f("ix_wilayat_governorate_code"), "wilayat", ["governorate_code"], unique=False
    )
    op.create_table(
        "notification",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("reminder_id", sa.UUID(), nullable=True),
        sa.Column("channel", sa.String(length=16), nullable=False),
        sa.Column("subject", sa.String(length=255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=8), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('pending','sent','failed')", name=op.f("ck_notification_status")
        ),
        sa.ForeignKeyConstraint(
            ["reminder_id"],
            ["reminder.id"],
            name=op.f("fk_notification_reminder_id_reminder"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["app_user.id"],
            name=op.f("fk_notification_user_id_app_user"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_notification")),
    )
    op.create_index(op.f("ix_notification_user_id"), "notification", ["user_id"], unique=False)
    op.create_table(
        "plan_item",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("plan_id", sa.UUID(), nullable=False),
        sa.Column("step_id", sa.UUID(), nullable=False),
        sa.Column("step_version", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("done", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["plan_id"], ["plan.id"], name=op.f("fk_plan_item_plan_id_plan"), ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["step_id"], ["step.id"], name=op.f("fk_plan_item_step_id_step"), ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_plan_item")),
        sa.UniqueConstraint("plan_id", "step_id", name="uq_plan_item_step"),
    )
    op.create_index(op.f("ix_plan_item_plan_id"), "plan_item", ["plan_id"], unique=False)
    op.create_table(
        "programme_source",
        sa.Column("programme_id", sa.UUID(), nullable=False),
        sa.Column("source_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(
            ["programme_id"],
            ["programme.id"],
            name=op.f("fk_programme_source_programme_id_programme"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["source.id"],
            name=op.f("fk_programme_source_source_id_source"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("programme_id", "source_id", name=op.f("pk_programme_source")),
    )
    op.create_table(
        "programme_translation",
        sa.Column("programme_id", sa.UUID(), nullable=False),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("details", sa.Text(), nullable=False),
        sa.Column("how_to_apply", sa.Text(), nullable=False),
        sa.CheckConstraint("locale IN ('ar','en')", name=op.f("ck_programme_translation_locale")),
        sa.ForeignKeyConstraint(
            ["programme_id"],
            ["programme.id"],
            name=op.f("fk_programme_translation_programme_id_programme"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("programme_id", "locale", name=op.f("pk_programme_translation")),
    )
    op.create_table(
        "step_dependency",
        sa.Column("step_id", sa.UUID(), nullable=False),
        sa.Column("depends_on_id", sa.UUID(), nullable=False),
        sa.CheckConstraint(
            "step_id <> depends_on_id", name=op.f("ck_step_dependency_ck_step_dependency_not_self")
        ),
        sa.ForeignKeyConstraint(
            ["depends_on_id"],
            ["step.id"],
            name=op.f("fk_step_dependency_depends_on_id_step"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["step_id"],
            ["step.id"],
            name=op.f("fk_step_dependency_step_id_step"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("step_id", "depends_on_id", name=op.f("pk_step_dependency")),
    )
    op.create_table(
        "step_source",
        sa.Column("step_id", sa.UUID(), nullable=False),
        sa.Column("source_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["source.id"],
            name=op.f("fk_step_source_source_id_source"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["step_id"], ["step.id"], name=op.f("fk_step_source_step_id_step"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("step_id", "source_id", name=op.f("pk_step_source")),
    )
    op.create_table(
        "step_translation",
        sa.Column("step_id", sa.UUID(), nullable=False),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("purpose", sa.Text(), nullable=False),
        sa.Column("how", sa.Text(), nullable=False),
        sa.Column("documents", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.CheckConstraint("locale IN ('ar','en')", name=op.f("ck_step_translation_locale")),
        sa.ForeignKeyConstraint(
            ["step_id"],
            ["step.id"],
            name=op.f("fk_step_translation_step_id_step"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("step_id", "locale", name=op.f("pk_step_translation")),
    )
    op.create_table(
        "support_centre",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("kind", sa.String(length=24), nullable=False),
        sa.Column("organisation_id", sa.UUID(), nullable=True),
        sa.Column("governorate_code", sa.String(length=32), nullable=False),
        sa.Column("wilayat_code", sa.String(length=48), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("phone", sa.String(length=32), nullable=True),
        sa.Column("website_url", sa.String(length=2048), nullable=True),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("author_sub", sa.String(length=255), nullable=True),
        sa.Column("reviewer_sub", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_verified_at", sa.Date(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "kind IN ('sanad','incubator','authority_office','bank_branch','other')",
            name=op.f("ck_support_centre_kind"),
        ),
        sa.CheckConstraint(
            "status IN ('draft','in_review','published','archived')",
            name=op.f("ck_support_centre_status"),
        ),
        sa.CheckConstraint(
            "latitude IS NULL OR (latitude BETWEEN 16 AND 27)",
            name=op.f("ck_support_centre_lat_oman"),
        ),
        sa.CheckConstraint(
            "longitude IS NULL OR (longitude BETWEEN 51 AND 60)",
            name=op.f("ck_support_centre_lng_oman"),
        ),
        sa.CheckConstraint(
            "reviewer_sub IS NULL OR author_sub IS NULL OR reviewer_sub <> author_sub",
            name=op.f("ck_support_centre_reviewer_differs"),
        ),
        sa.CheckConstraint("version >= 0", name=op.f("ck_support_centre_version")),
        sa.ForeignKeyConstraint(
            ["governorate_code"],
            ["governorate.code"],
            name=op.f("fk_support_centre_governorate_code_governorate"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["organisation_id"],
            ["organisation.id"],
            name=op.f("fk_support_centre_organisation_id_organisation"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["wilayat_code"],
            ["wilayat.code"],
            name=op.f("fk_support_centre_wilayat_code_wilayat"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_support_centre")),
        sa.UniqueConstraint("slug", name=op.f("uq_support_centre_slug")),
    )
    op.create_index(
        op.f("ix_support_centre_governorate_code"),
        "support_centre",
        ["governorate_code"],
        unique=False,
    )
    op.create_table(
        "support_centre_translation",
        sa.Column("centre_id", sa.UUID(), nullable=False),
        sa.Column("locale", sa.String(length=2), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("hours", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "locale IN ('ar','en')", name=op.f("ck_support_centre_translation_locale")
        ),
        sa.ForeignKeyConstraint(
            ["centre_id"],
            ["support_centre.id"],
            name=op.f("fk_support_centre_translation_centre_id_support_centre"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("centre_id", "locale", name=op.f("pk_support_centre_translation")),
    )
    for table in ("audit_event", "content_revision"):
        op.execute(
            f"CREATE TRIGGER {table}_append_only BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION masar_forbid_change()"
        )
    # ### end Alembic commands ###


def downgrade() -> None:
    for table in ("audit_event", "content_revision"):
        op.execute(f"DROP TRIGGER IF EXISTS {table}_append_only ON {table}")
    op.drop_table("support_centre_translation")
    op.drop_index(op.f("ix_support_centre_governorate_code"), table_name="support_centre")
    op.drop_table("support_centre")
    op.drop_table("step_translation")
    op.drop_table("step_source")
    op.drop_table("step_dependency")
    op.drop_table("programme_translation")
    op.drop_table("programme_source")
    op.drop_index(op.f("ix_plan_item_plan_id"), table_name="plan_item")
    op.drop_table("plan_item")
    op.drop_index(op.f("ix_notification_user_id"), table_name="notification")
    op.drop_table("notification")
    op.drop_index(op.f("ix_wilayat_governorate_code"), table_name="wilayat")
    op.drop_table("wilayat")
    op.drop_index(op.f("ix_step_organisation_id"), table_name="step")
    op.drop_table("step")
    op.drop_index(op.f("ix_reminder_user_id"), table_name="reminder")
    op.drop_table("reminder")
    op.drop_index(op.f("ix_programme_organisation_id"), table_name="programme")
    op.drop_table("programme")
    op.drop_index(op.f("ix_plan_user_id"), table_name="plan")
    op.drop_table("plan")
    op.drop_table("organisation_translation")
    op.drop_table("organisation_source")
    op.drop_table("idempotency_key")
    op.drop_index(op.f("ix_consent_record_user_id"), table_name="consent_record")
    op.drop_table("consent_record")
    op.drop_table("business_profile")
    op.drop_table("article_translation")
    op.drop_table("article_source")
    op.drop_table("source")
    op.drop_table("sector")
    op.drop_index("ix_search_document_tsv", table_name="search_document", postgresql_using="gin")
    op.drop_index(
        "ix_search_document_norm_title_trgm",
        table_name="search_document",
        postgresql_using="gin",
        postgresql_ops={"norm_title": "gin_trgm_ops"},
    )
    op.drop_table("search_document")
    op.drop_table("organisation")
    op.drop_table("governorate")
    op.drop_index(op.f("ix_content_revision_entity_id"), table_name="content_revision")
    op.drop_table("content_revision")
    op.drop_index(op.f("ix_audit_event_at"), table_name="audit_event")
    op.drop_index(op.f("ix_audit_event_actor_sub"), table_name="audit_event")
    op.drop_table("audit_event")
    op.drop_table("article")
    op.drop_table("app_user")
    # ### end Alembic commands ###
    op.execute("DROP FUNCTION IF EXISTS masar_forbid_change()")
    op.execute("DROP FUNCTION IF EXISTS masar_normalize(text)")
