"""Wave 3 Governance & Sourced Salary Benchmarks (2 tables).

Revision ID: 021_career_governance_reviews
Revises: 020_career_paths_competencies
Create Date: 2026-12-16
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "021_career_governance_reviews"
down_revision: str | None = "020_career_paths_competencies"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "career_data_reviews",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("entity_type", sa.String(48), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "submitter_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "reviewer_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'pending'"),
        ),
        sa.Column(
            "checklist_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column("submit_notes", sa.Text(), nullable=True),
        sa.Column("review_notes", sa.Text(), nullable=True),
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
        sa.CheckConstraint(
            "entity_type IN ('career_occupation', 'career_path_version', "
            "'regulatory_rule', 'salary_benchmark')",
            name="ck_career_data_reviews_entity_type",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="ck_career_data_reviews_status",
        ),
        sa.CheckConstraint(
            "reviewer_id IS NULL OR reviewer_id <> submitter_id",
            name="ck_career_data_reviews_two_person",
        ),
    )
    op.create_index("idx_career_data_reviews_status", "career_data_reviews", ["status"])
    op.create_index(
        "idx_career_data_reviews_entity",
        "career_data_reviews",
        ["entity_type", "entity_id"],
    )

    op.create_table(
        "salary_benchmarks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("job_level_code", sa.String(64), nullable=False),
        sa.Column(
            "jurisdiction",
            sa.String(16),
            nullable=False,
            server_default=sa.text("'VN'"),
        ),
        sa.Column(
            "currency",
            sa.String(8),
            nullable=False,
            server_default=sa.text("'VND'"),
        ),
        sa.Column("p25_monthly", sa.Integer(), nullable=False),
        sa.Column("p50_monthly", sa.Integer(), nullable=False),
        sa.Column("p75_monthly", sa.Integer(), nullable=False),
        sa.Column("source_name", sa.String(200), nullable=False),
        sa.Column("source_url", sa.String(500), nullable=True),
        sa.Column("sample_year", sa.SmallInteger(), nullable=False),
        sa.Column(
            "verification_status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'unverified'"),
        ),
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
        sa.CheckConstraint(
            "p25_monthly >= 0 AND p50_monthly >= p25_monthly AND p75_monthly >= p50_monthly",
            name="ck_salary_benchmarks_percentiles",
        ),
        sa.CheckConstraint(
            "verification_status IN ('unverified', 'pending_review', 'verified')",
            name="ck_salary_benchmarks_verification",
        ),
    )
    op.create_index("idx_salary_benchmarks_occ", "salary_benchmarks", ["occupation_id"])


def downgrade() -> None:
    op.drop_index("idx_salary_benchmarks_occ", table_name="salary_benchmarks")
    op.drop_table("salary_benchmarks")
    op.drop_index("idx_career_data_reviews_entity", table_name="career_data_reviews")
    op.drop_index("idx_career_data_reviews_status", table_name="career_data_reviews")
    op.drop_table("career_data_reviews")
