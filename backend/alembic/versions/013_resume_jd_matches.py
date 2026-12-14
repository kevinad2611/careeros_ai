"""013_resume_jd_matches: persist CV-vs-JD match results and rewrite suggestions.

Revision ID: 013_resume_jd_matches
Revises: 012_growth_v21_platform
Create Date: 2026-12-12 14:50:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "013_resume_jd_matches"
down_revision: str | Sequence[str] | None = "012_growth_v21_platform"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "resume_jd_matches",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "resume_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("resumes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("job_title", sa.String(length=160), nullable=True),
        sa.Column("job_description", sa.Text(), nullable=False),
        sa.Column("language", sa.String(length=8), nullable=False, server_default=sa.text("'vi'")),
        sa.Column("match_score", sa.SmallInteger(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column(
            "matched_keywords",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "missing_keywords",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("model_used", sa.String(length=64), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("match_score BETWEEN 0 AND 100", name="ck_resume_jd_matches_score"),
    )
    op.create_index(
        "idx_resume_jd_matches_resume_created",
        "resume_jd_matches",
        ["resume_id", "created_at"],
    )
    op.create_index(
        "idx_resume_jd_matches_user_created",
        "resume_jd_matches",
        ["user_id", "created_at"],
    )

    op.create_table(
        "resume_jd_suggestions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "match_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("resume_jd_matches.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("sort_order", sa.SmallInteger(), nullable=False, server_default=sa.text("0")),
        sa.Column("section", sa.String(length=80), nullable=False),
        sa.Column("current_excerpt", sa.Text(), nullable=False),
        sa.Column("suggested_rewrite", sa.Text(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("target_profile_section", sa.String(length=24), nullable=True),
        sa.Column("target_item_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("target_label", sa.String(length=320), nullable=True),
        sa.Column(
            "sync_status",
            sa.String(length=16),
            nullable=False,
            server_default=sa.text("'unsynced'"),
        ),
        sa.Column("sync_mode", sa.String(length=16), nullable=True),
        sa.Column("synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "sync_status IN ('unsynced', 'synced')",
            name="ck_resume_jd_suggestions_sync_status",
        ),
    )
    op.create_index(
        "idx_resume_jd_suggestions_match",
        "resume_jd_suggestions",
        ["match_id", "sort_order"],
    )


def downgrade() -> None:
    op.drop_index("idx_resume_jd_suggestions_match", table_name="resume_jd_suggestions")
    op.drop_table("resume_jd_suggestions")
    op.drop_index("idx_resume_jd_matches_user_created", table_name="resume_jd_matches")
    op.drop_index("idx_resume_jd_matches_resume_created", table_name="resume_jd_matches")
    op.drop_table("resume_jd_matches")
