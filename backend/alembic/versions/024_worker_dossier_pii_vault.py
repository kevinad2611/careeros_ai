"""Phase 12 Stage 2: Worker Dossier (Blue-collar & Multi-skill) + Encrypted CCCD Vault metadata.

Revision ID: 024_worker_dossier_pii_vault
Revises: 023_vn_locations_and_residency
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "024_worker_dossier_pii_vault"
down_revision: str | Sequence[str] | None = "023_vn_locations_and_residency"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "worker_dossiers",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "worker_tier",
            sa.String(length=32),
            server_default=sa.text("'unskilled_general'"),
            nullable=False,
        ),
        sa.Column("phone_number", sa.String(length=24), nullable=True),
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        sa.Column("gender", sa.String(length=16), nullable=True),
        sa.Column("ethnicity", sa.String(length=40), server_default=sa.text("'Kinh'"), nullable=False),
        sa.Column(
            "education_level",
            sa.String(length=32),
            server_default=sa.text("'thpt'"),
            nullable=False,
        ),
        sa.Column(
            "shift_preferences",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "availability_status",
            sa.String(length=24),
            server_default=sa.text("'immediate'"),
            nullable=False,
        ),
        sa.Column("expected_salary_vnd", sa.Integer(), nullable=True),
        sa.Column(
            "licenses_and_certs",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "practical_skills",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "years_practical_exp",
            sa.SmallInteger(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("health_status_note", sa.String(length=120), nullable=True),
        sa.Column("desired_job_note", sa.String(length=300), nullable=True),
        sa.Column(
            "has_cccd_vault",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("cccd_masked_preview", sa.String(length=32), nullable=True),
        sa.Column("cccd_vault_file_name", sa.String(length=120), nullable=True),
        sa.Column("cccd_issue_date", sa.Date(), nullable=True),
        sa.Column("cccd_issue_place", sa.String(length=160), nullable=True),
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
            "worker_tier IN ('unskilled_general', 'skilled_trade', 'multi_skilled', 'formal_professional')",
            name="ck_worker_dossiers_tier",
        ),
        sa.CheckConstraint(
            "availability_status IN ('immediate', 'within_7_days', 'within_30_days', 'negotiable')",
            name="ck_worker_dossiers_availability",
        ),
        sa.CheckConstraint(
            "gender IS NULL OR gender IN ('male', 'female', 'other')",
            name="ck_worker_dossiers_gender",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", name="uq_worker_dossiers_user_id"),
    )
    op.create_index(
        "idx_worker_dossiers_tier_avail",
        "worker_dossiers",
        ["worker_tier", "availability_status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_worker_dossiers_tier_avail", table_name="worker_dossiers")
    op.drop_table("worker_dossiers")
