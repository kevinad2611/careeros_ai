"""Wave 2 Career Intelligence: Paths, Competencies & Regulatory Rules (7 tables).

Revision ID: 020_career_paths_competencies
Revises: 019_career_occupations_core
Create Date: 2026-12-16
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "020_career_paths_competencies"
down_revision: str | None = "019_career_occupations_core"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "skill_rubrics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("code", sa.String(80), nullable=False, unique=True),
        sa.Column("name_vi", sa.String(160), nullable=False),
        sa.Column("name_en", sa.String(160), nullable=False),
        sa.Column(
            "category",
            sa.String(48),
            nullable=False,
            server_default=sa.text("'core'"),
        ),
        sa.Column(
            "rubric_levels_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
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
    )

    op.create_table(
        "role_skills",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "occupation_role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("occupation_roles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "skill_rubric_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skill_rubrics.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "importance",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'core'"),
        ),
        sa.Column(
            "target_level",
            sa.SmallInteger(),
            nullable=False,
            server_default=sa.text("2"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "occupation_role_id",
            "skill_rubric_id",
            name="uq_role_skills_pair",
        ),
        sa.CheckConstraint(
            "importance IN ('core', 'optional', 'regulatory')",
            name="ck_role_skills_importance",
        ),
        sa.CheckConstraint(
            "target_level BETWEEN 1 AND 5",
            name="ck_role_skills_target_level",
        ),
    )

    op.create_table(
        "career_path_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'draft'"),
        ),
        sa.Column("notes", sa.Text(), nullable=True),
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
            "occupation_id",
            "version",
            name="uq_career_path_versions_occ_ver",
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'in_review', 'published', 'archived')",
            name="ck_career_path_versions_status",
        ),
    )
    op.create_index("idx_career_path_versions_occ", "career_path_versions", ["occupation_id"])

    op.create_table(
        "career_path_nodes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "path_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_path_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "occupation_role_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("occupation_roles.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("label_vi", sa.String(160), nullable=False),
        sa.Column("label_en", sa.String(160), nullable=False),
        sa.Column(
            "track_type",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'ic'"),
        ),
        sa.Column("pos_x", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("pos_y", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "track_type IN ('ic', 'management', 'craft', 'academic', 'entrepreneurial')",
            name="ck_career_path_nodes_track",
        ),
    )
    op.create_index("idx_career_path_nodes_version", "career_path_nodes", ["path_version_id"])

    op.create_table(
        "career_path_edges",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "path_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_path_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "from_node_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_path_nodes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "to_node_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_path_nodes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "edge_type",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'promotion'"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "from_node_id <> to_node_id",
            name="ck_career_path_edges_no_self_loop",
        ),
        sa.CheckConstraint(
            "edge_type IN ('promotion', 'lateral', 'pivot')",
            name="ck_career_path_edges_type",
        ),
        sa.UniqueConstraint(
            "path_version_id",
            "from_node_id",
            "to_node_id",
            name="uq_career_path_edges_pair",
        ),
    )
    op.create_index("idx_career_path_edges_version", "career_path_edges", ["path_version_id"])

    op.create_table(
        "transition_requirements",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "edge_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_path_edges.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("min_months", sa.Integer(), nullable=False, server_default=sa.text("12")),
        sa.Column(
            "required_skills_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "required_evidence_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("notes_vi", sa.Text(), nullable=True),
        sa.Column("notes_en", sa.Text(), nullable=True),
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
        sa.CheckConstraint("min_months >= 0", name="ck_transition_req_min_months"),
    )

    op.create_table(
        "regulatory_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "occupation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("career_occupations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "jurisdiction",
            sa.String(16),
            nullable=False,
            server_default=sa.text("'VN'"),
        ),
        sa.Column("license_name_vi", sa.String(200), nullable=False),
        sa.Column("license_name_en", sa.String(200), nullable=False),
        sa.Column("issuing_authority", sa.String(200), nullable=True),
        sa.Column(
            "verification_status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'unverified'"),
        ),
        sa.Column("source_url", sa.String(500), nullable=True),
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
            "verification_status IN ('unverified', 'pending_review', 'verified')",
            name="ck_regulatory_rules_verification",
        ),
    )
    op.create_index("idx_regulatory_rules_occ", "regulatory_rules", ["occupation_id"])


def downgrade() -> None:
    op.drop_index("idx_regulatory_rules_occ", table_name="regulatory_rules")
    op.drop_table("regulatory_rules")
    op.drop_table("transition_requirements")
    op.drop_index("idx_career_path_edges_version", table_name="career_path_edges")
    op.drop_table("career_path_edges")
    op.drop_index("idx_career_path_nodes_version", table_name="career_path_nodes")
    op.drop_table("career_path_nodes")
    op.drop_index("idx_career_path_versions_occ", table_name="career_path_versions")
    op.drop_table("career_path_versions")
    op.drop_table("role_skills")
    op.drop_table("skill_rubrics")
