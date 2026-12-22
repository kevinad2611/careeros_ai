"""Phase 12 Stage 5: Employer B2B Plans, Credit Wallet & B2B Billing Orders.

Revision ID: 027_employer_b2b_billing
Revises: 026_employer_job_postings
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "027_employer_b2b_billing"
down_revision: str | Sequence[str] | None = "026_employer_job_postings"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "employer_b2b_plans",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=48), nullable=False),
        sa.Column("name_vi", sa.String(length=160), nullable=False),
        sa.Column("description_vi", sa.String(length=400), nullable=False),
        sa.Column("billing_model", sa.String(length=32), nullable=False),
        sa.Column("price_vnd", sa.Integer(), nullable=False),
        sa.Column("duration_days", sa.SmallInteger(), nullable=False),
        sa.Column("job_post_credits", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column(
            "candidate_search_credits", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("sort_order", sa.SmallInteger(), server_default=sa.text("0"), nullable=False),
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
            "billing_model IN ('per_post', 'per_candidate_pack', 'daily', "
            "'weekly', 'monthly', 'quarterly', 'yearly')",
            name="ck_employer_b2b_plans_model",
        ),
        sa.CheckConstraint("price_vnd > 0", name="ck_employer_b2b_plans_price_pos"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_employer_b2b_plans_code"),
    )

    op.create_table(
        "employer_wallets",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("employer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("job_post_credits", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("candidate_credits", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("active_plan_code", sa.String(length=48), nullable=True),
        sa.Column("active_until", sa.DateTime(timezone=True), nullable=True),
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
        sa.CheckConstraint("job_post_credits >= 0", name="ck_employer_wallets_job_credits_nonneg"),
        sa.CheckConstraint(
            "candidate_credits >= 0", name="ck_employer_wallets_cand_credits_nonneg"
        ),
        sa.ForeignKeyConstraint(["employer_id"], ["employer_accounts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("employer_id", name="uq_employer_wallets_employer_id"),
    )

    op.create_table(
        "employer_b2b_orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_code", sa.String(length=48), nullable=False),
        sa.Column("employer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("plan_code", sa.String(length=48), nullable=False),
        sa.Column("billing_model", sa.String(length=32), nullable=False),
        sa.Column("amount_vnd", sa.Integer(), nullable=False),
        sa.Column("job_post_credits", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("candidate_credits", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("duration_days", sa.SmallInteger(), nullable=False),
        sa.Column(
            "payment_method",
            sa.String(length=32),
            server_default=sa.text("'payos_vietqr'"),
            nullable=False,
        ),
        sa.Column("payment_ref", sa.String(length=64), nullable=False),
        sa.Column("checkout_url", sa.String(length=500), nullable=True),
        sa.Column("qr_code_data", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.String(length=24),
            server_default=sa.text("'pending'"),
            nullable=False,
        ),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), nullable=True),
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
            "status IN ('pending', 'paid', 'cancelled', 'expired')",
            name="ck_employer_b2b_orders_status",
        ),
        sa.ForeignKeyConstraint(["employer_id"], ["employer_accounts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["approved_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("order_code", name="uq_employer_b2b_orders_code"),
    )
    op.create_index(
        "idx_employer_b2b_orders_emp_status",
        "employer_b2b_orders",
        ["employer_id", "status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_employer_b2b_orders_emp_status", table_name="employer_b2b_orders")
    op.drop_table("employer_b2b_orders")
    op.drop_table("employer_wallets")
    op.drop_table("employer_b2b_plans")
