"""Wave 1 Cross-Industry Career Domain Core (7 tables + 2 nullable user_profiles columns).

Revision ID: 019_career_occupations_core
Revises: 018_taxonomy_master_data
Create Date: 2026-12-16
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "019_career_occupations_core"
down_revision: str | None = "018_taxonomy_master_data"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "career_occupations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("code", sa.String(80), nullable=False, unique=True),
        sa.Column("name_vi", sa.String(160), nullable=False),
        sa.Column("name_en", sa.String(160), nullable=False),
        sa.Column("summary_vi", sa.Text(), nullable=True),
        sa.Column("summary_en", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'draft'"),
        ),
        sa.Column(
            "verification_status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'unverified'"),
        ),
        sa.Column("version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "is_regulated",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column(
            "profile_config_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "rubric_config_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "glossary_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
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
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('draft', 'in_review', 'published', 'archived')",
            name="ck_career_occupations_status",
        ),
        sa.CheckConstraint(
            "verification_status IN ('unverified', 'pending_review', 'verified')",
            name="ck_career_occupations_verification_status",
        ),
    )
    op.create_index("idx_career_occupations_status", "career_occupations", ["status"])

    op.create_table(
        "occupation_specializations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "specialization_node_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("taxonomy_nodes.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("is_primary", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "occupation_id",
            "specialization_node_id",
            name="uq_occupation_specialization_pair",
        ),
    )
    op.create_index(
        "idx_occupation_spec_node",
        "occupation_specializations",
        ["specialization_node_id"],
    )

    op.create_table(
        "occupation_sources",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("source_framework", sa.String(64), nullable=False),
        sa.Column("source_code", sa.String(64), nullable=True),
        sa.Column("source_url", sa.String(500), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )

    op.create_table(
        "job_roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("code", sa.String(80), nullable=False, unique=True),
        sa.Column("name_vi", sa.String(160), nullable=False),
        sa.Column("name_en", sa.String(160), nullable=False),
        sa.Column(
            "career_track",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'ic'"),
        ),
        sa.Column("description_vi", sa.Text(), nullable=True),
        sa.Column("description_en", sa.Text(), nullable=True),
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
            "career_track IN ('ic', 'management', 'craft', 'academic', 'entrepreneurial')",
            name="ck_job_roles_career_track",
        ),
    )

    op.create_table(
        "job_levels",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("code", sa.String(64), nullable=False, unique=True),
        sa.Column("name_vi", sa.String(120), nullable=False),
        sa.Column("name_en", sa.String(120), nullable=False),
        sa.Column("rank_order", sa.SmallInteger(), nullable=False, server_default=sa.text("1")),
        sa.Column("skill_stage", sa.String(32), nullable=False),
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
            "skill_stage IN ('entry_unskilled', 'skilled_worker', 'junior', 'mid', "
            "'senior', 'lead', 'manager', 'director', 'executive')",
            name="ck_job_levels_skill_stage",
        ),
    )

    op.create_table(
        "occupation_roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "job_role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("job_roles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "job_level_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("job_levels.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("is_entry_point", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "occupation_id",
            "job_role_id",
            "job_level_id",
            name="uq_occupation_role_level",
        ),
    )

    op.create_table(
        "career_user_positions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "job_role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("job_roles.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "job_level_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("job_levels.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("custom_title", sa.String(160), nullable=True),
        sa.Column(
            "employment_status",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'employed'"),
        ),
        sa.Column(
            "education_status",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'none'"),
        ),
        sa.Column("is_current", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("started_at", sa.Date(), nullable=True),
        sa.Column("ended_at", sa.Date(), nullable=True),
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
            "employment_status IN ('unemployed', 'employed', "
            "'self_employed', 'freelance', 'student')",
            name="ck_career_user_positions_employment",
        ),
        sa.CheckConstraint(
            "education_status IN ('none', 'high_school', 'vocational', 'student', "
            "'associate', 'bachelor', 'master', 'doctorate')",
            name="ck_career_user_positions_education",
        ),
    )
    op.create_index(
        "idx_career_user_positions_user_current",
        "career_user_positions",
        ["user_id", "is_current"],
    )

    op.add_column(
        "user_profiles",
        sa.Column("career_goal_intent", sa.String(32), nullable=True),
    )
    op.add_column(
        "user_profiles",
        sa.Column(
            "primary_occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_check_constraint(
        "ck_user_profiles_career_goal_intent",
        "user_profiles",
        "career_goal_intent IS NULL OR career_goal_intent IN "
        "('find_job', 'grow_current', 'switch_career', 'exploring')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_user_profiles_career_goal_intent", "user_profiles", type_="check")
    op.drop_column("user_profiles", "primary_occupation_id")
    op.drop_column("user_profiles", "career_goal_intent")

    op.drop_index("idx_career_user_positions_user_current", table_name="career_user_positions")
    op.drop_table("career_user_positions")
    op.drop_table("occupation_roles")
    op.drop_table("job_levels")
    op.drop_table("job_roles")
    op.drop_table("occupation_sources")
    op.drop_index("idx_occupation_spec_node", table_name="occupation_specializations")
    op.drop_table("occupation_specializations")
    op.drop_index("idx_career_occupations_status", table_name="career_occupations")
    op.drop_table("career_occupations")
