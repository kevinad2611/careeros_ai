"""Bilingual content engine tables & user locale preferences (CR-CP-002).

Revision ID: 017_bilingual_content_engine
Revises: 016_vietcombank_payments
Create Date: 2026-12-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "017_bilingual_content_engine"
down_revision: str | None = "016_vietcombank_payments"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "user_profiles",
        sa.Column(
            "preferred_locale",
            sa.String(8),
            nullable=False,
            server_default=sa.text("'vi'"),
        ),
    )
    op.add_column(
        "user_profiles",
        sa.Column(
            "bilingual_auto_translate_consent",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.create_check_constraint(
        "ck_user_profiles_preferred_locale",
        "user_profiles",
        "preferred_locale IN ('vi', 'en')",
    )

    op.create_table(
        "localized_content",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("entity_type", sa.String(48), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("field_name", sa.String(64), nullable=False),
        sa.Column("locale", sa.String(8), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("source_version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "translation_status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'ready'"),
        ),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "entity_type",
            "entity_id",
            "field_name",
            "locale",
            name="uq_localized_content_entity_field_locale",
        ),
        sa.CheckConstraint("locale IN ('vi', 'en')", name="ck_localized_content_locale"),
        sa.CheckConstraint(
            "translation_status IN ('pending', 'ready', 'stale', 'failed', 'needs_review')",
            name="ck_localized_content_status",
        ),
    )
    op.create_index(
        "idx_localized_content_lookup",
        "localized_content",
        ["entity_type", "entity_id", "locale"],
    )

    op.create_table(
        "translation_jobs",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("entity_type", sa.String(48), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("field_name", sa.String(64), nullable=False),
        sa.Column("source_locale", sa.String(8), nullable=False, server_default=sa.text("'vi'")),
        sa.Column("target_locale", sa.String(8), nullable=False, server_default=sa.text("'en'")),
        sa.Column("source_version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("status", sa.String(24), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default=sa.text("3")),
        sa.Column("error_code", sa.String(64), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "is_sensitive",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column(
            "requested_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint("source_locale IN ('vi', 'en')", name="ck_translation_jobs_src_locale"),
        sa.CheckConstraint("target_locale IN ('vi', 'en')", name="ck_translation_jobs_tgt_locale"),
        sa.CheckConstraint(
            "status IN ('pending', 'ready', 'stale', 'failed', 'needs_review')",
            name="ck_translation_jobs_status",
        ),
    )
    op.create_index(
        "idx_translation_jobs_status_created",
        "translation_jobs",
        ["status", "created_at"],
    )
    op.create_index(
        "idx_translation_jobs_entity",
        "translation_jobs",
        ["entity_type", "entity_id", "field_name"],
    )


def downgrade() -> None:
    op.drop_index("idx_translation_jobs_entity", table_name="translation_jobs")
    op.drop_index("idx_translation_jobs_status_created", table_name="translation_jobs")
    op.drop_table("translation_jobs")

    op.drop_index("idx_localized_content_lookup", table_name="localized_content")
    op.drop_table("localized_content")

    op.drop_constraint("ck_user_profiles_preferred_locale", "user_profiles", type_="check")
    op.drop_column("user_profiles", "bilingual_auto_translate_consent")
    op.drop_column("user_profiles", "preferred_locale")
