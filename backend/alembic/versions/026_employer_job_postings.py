"""Phase 12 Stage 4: Employer Job Postings & Job-to-Candidate Matching Engine.

Revision ID: 026_employer_job_postings
Revises: 025_employer_portal_invites
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "026_employer_job_postings"
down_revision: str | Sequence[str] | None = "025_employer_portal_invites"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "employer_job_postings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("employer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column(
            "worker_tier",
            sa.String(length=32),
            server_default=sa.text("'unskilled_general'"),
            nullable=False,
        ),
        sa.Column(
            "position_level",
            sa.String(length=64),
            server_default=sa.text("'Công nhân / Nhân viên'"),
            nullable=False,
        ),
        sa.Column("job_description", sa.Text(), nullable=False),
        sa.Column("requirements_text", sa.Text(), nullable=True),
        sa.Column(
            "work_schedule_types",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "statutory_benefits",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "extra_benefits",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column("salary_min_vnd", sa.Integer(), nullable=True),
        sa.Column("salary_max_vnd", sa.Integer(), nullable=True),
        sa.Column(
            "salary_negotiable",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "headcount",
            sa.SmallInteger(),
            server_default=sa.text("1"),
            nullable=False,
        ),
        sa.Column(
            "required_skills",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "required_licenses",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "min_years_exp",
            sa.SmallInteger(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "max_distance_km",
            sa.SmallInteger(),
            server_default=sa.text("25"),
            nullable=False,
        ),
        sa.Column("province_code", sa.String(length=16), nullable=True),
        sa.Column("ward_code", sa.String(length=24), nullable=True),
        sa.Column("industrial_zone_code", sa.String(length=48), nullable=True),
        sa.Column("work_address_detail", sa.String(length=255), nullable=True),
        sa.Column(
            "status",
            sa.String(length=24),
            server_default=sa.text("'open'"),
            nullable=False,
        ),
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
            "worker_tier IN ('unskilled_general', 'skilled_trade', "
            "'multi_skilled', 'formal_professional')",
            name="ck_employer_job_postings_worker_tier",
        ),
        sa.CheckConstraint(
            "status IN ('open', 'paused', 'closed')",
            name="ck_employer_job_postings_status",
        ),
        sa.ForeignKeyConstraint(["employer_id"], ["employer_accounts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["province_code"], ["vn_admin_provinces.code"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["ward_code"], ["vn_admin_wards.code"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(
            ["industrial_zone_code"], ["vn_industrial_zones.code"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_employer_job_postings_emp_status",
        "employer_job_postings",
        ["employer_id", "status"],
        unique=False,
    )
    op.create_index(
        "idx_employer_job_postings_province_tier",
        "employer_job_postings",
        ["province_code", "worker_tier", "status"],
        unique=False,
    )

    op.add_column(
        "interview_invitations",
        sa.Column("job_posting_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_interview_invitations_job_posting",
        "interview_invitations",
        "employer_job_postings",
        ["job_posting_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_interview_invitations_job_posting", "interview_invitations", type_="foreignkey"
    )
    op.drop_column("interview_invitations", "job_posting_id")
    op.drop_index("idx_employer_job_postings_province_tier", table_name="employer_job_postings")
    op.drop_index("idx_employer_job_postings_emp_status", table_name="employer_job_postings")
    op.drop_table("employer_job_postings")
