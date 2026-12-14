"""015_plan_entitlements_catalog: Plan Versioning, Centralized Entitlements & Quota Ledger.

Revision ID: 015_plan_entitlements_catalog
Revises: 014_control_panel_rbac_config
Create Date: 2026-12-14 07:30:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "015_plan_entitlements_catalog"
down_revision: str | Sequence[str] | None = "014_control_panel_rbac_config"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # 1. plan_versions
    op.create_table(
        "plan_versions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("plan_code", sa.String(length=48), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "status",
            sa.String(length=24),
            nullable=False,
            server_default=sa.text("'draft'"),
        ),
        sa.Column("name_vi", sa.String(length=120), nullable=False),
        sa.Column("name_en", sa.String(length=120), nullable=False),
        sa.Column("description_vi", sa.Text(), nullable=True),
        sa.Column("description_en", sa.Text(), nullable=True),
        sa.Column(
            "billing_type",
            sa.String(length=24),
            nullable=False,
            server_default=sa.text("'one_time'"),
        ),
        sa.Column("price_vnd", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "currency",
            sa.String(length=3),
            nullable=False,
            server_default=sa.text("'VND'"),
        ),
        sa.Column("duration_days", sa.Integer(), nullable=True),
        sa.Column("ai_quota_limit", sa.Integer(), nullable=True),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("effective_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "submitted_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "approved_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("change_reason", sa.Text(), nullable=True),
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
        sa.UniqueConstraint("plan_code", "version_number", name="uq_plan_versions_code_ver"),
        sa.CheckConstraint(
            "status IN ('draft', 'pending_approval', 'published', 'archived')",
            name="ck_plan_versions_status",
        ),
        sa.CheckConstraint(
            "billing_type IN ('free', 'one_time', 'recurring')",
            name="ck_plan_versions_billing_type",
        ),
        sa.CheckConstraint("price_vnd >= 0", name="ck_plan_versions_price_non_negative"),
        sa.CheckConstraint(
            "duration_days IS NULL OR duration_days > 0",
            name="ck_plan_versions_duration_positive",
        ),
    )
    op.create_index("idx_plan_versions_code_status", "plan_versions", ["plan_code", "status"])

    # 2. plan_entitlements
    op.create_table(
        "plan_entitlements",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "plan_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("plan_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("feature_key", sa.String(length=64), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("quota_limit", sa.Integer(), nullable=True),
        sa.Column("quota_period", sa.String(length=24), nullable=True),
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
        sa.UniqueConstraint("plan_version_id", "feature_key", name="uq_plan_entitlements_ver_feat"),
    )
    op.create_index("idx_plan_entitlements_version", "plan_entitlements", ["plan_version_id"])

    # 3. quota_reservations
    op.create_table(
        "quota_reservations",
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
        sa.Column("idempotency_key", sa.String(length=128), nullable=False),
        sa.Column("feature", sa.String(length=48), nullable=False),
        sa.Column("billing_month", sa.String(length=7), nullable=False),
        sa.Column("units", sa.SmallInteger(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "status",
            sa.String(length=24),
            nullable=False,
            server_default=sa.text("'reserved'"),
        ),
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
        sa.UniqueConstraint("user_id", "idempotency_key", name="uq_quota_reservations_user_key"),
        sa.CheckConstraint(
            "status IN ('reserved', 'committed', 'released')",
            name="ck_quota_reservations_status",
        ),
    )
    op.create_index(
        "idx_quota_reservations_user_month",
        "quota_reservations",
        ["user_id", "billing_month", "status"],
    )


def downgrade() -> None:
    op.drop_index("idx_quota_reservations_user_month", table_name="quota_reservations")
    op.drop_table("quota_reservations")
    op.drop_index("idx_plan_entitlements_version", table_name="plan_entitlements")
    op.drop_table("plan_entitlements")
    op.drop_index("idx_plan_versions_code_status", table_name="plan_versions")
    op.drop_table("plan_versions")
