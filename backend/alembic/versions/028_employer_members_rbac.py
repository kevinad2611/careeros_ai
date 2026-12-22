"""Phase 12 Stage 6: Multi-Tenant Employer Team Members & Hierarchical B2B RBAC.

Revision ID: 028_employer_members_rbac
Revises: 027_employer_b2b_billing
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "028_employer_members_rbac"
down_revision: str | Sequence[str] | None = "027_employer_b2b_billing"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "employer_members",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("employer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "role",
            sa.String(length=32),
            server_default=sa.text("'recruiter'"),
            nullable=False,
        ),
        sa.Column("department", sa.String(length=100), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("invited_by", postgresql.UUID(as_uuid=True), nullable=True),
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
            "role IN ('owner', 'hr_admin', 'recruiter', 'hiring_manager', 'interviewer')",
            name="ck_employer_members_role",
        ),
        sa.ForeignKeyConstraint(["employer_id"], ["employer_accounts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["invited_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", name="uq_employer_members_user_id"),
    )
    op.create_index(
        "idx_employer_members_emp_active",
        "employer_members",
        ["employer_id", "is_active"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_employer_members_emp_active", table_name="employer_members")
    op.drop_table("employer_members")
