"""Master Data 3-level Career Taxonomy tables (CR-CP-001/TAX, P9.10).

Revision ID: 018_taxonomy_master_data
Revises: 017_bilingual_content_engine
Create Date: 2026-12-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "018_taxonomy_master_data"
down_revision: str | None = "017_bilingual_content_engine"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "taxonomy_nodes",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("code", sa.String(64), nullable=False, unique=True),
        sa.Column("level", sa.SmallInteger(), nullable=False),
        sa.Column(
            "parent_code",
            sa.String(64),
            sa.ForeignKey("taxonomy_nodes.code", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("name_vi", sa.String(200), nullable=False),
        sa.Column("name_en", sa.String(200), nullable=False),
        sa.Column("description_vi", sa.Text(), nullable=True),
        sa.Column("description_en", sa.Text(), nullable=True),
        sa.Column(
            "legacy_user_class",
            sa.String(32),
            nullable=False,
            server_default=sa.text("'engineer'"),
        ),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "effective_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.CheckConstraint("level IN (1, 2, 3)", name="ck_taxonomy_nodes_level"),
        sa.CheckConstraint(
            "(level = 1 AND parent_code IS NULL) OR "
            "(level IN (2, 3) AND parent_code IS NOT NULL)",
            name="ck_taxonomy_nodes_parent_level",
        ),
    )
    op.create_index(
        "idx_taxonomy_nodes_level_parent",
        "taxonomy_nodes",
        ["level", "parent_code", "sort_order"],
    )
    op.create_index(
        "idx_taxonomy_nodes_active",
        "taxonomy_nodes",
        ["is_active", "deleted_at"],
    )

    op.create_table(
        "taxonomy_aliases",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("old_code", sa.String(64), nullable=False, unique=True),
        sa.Column(
            "canonical_code",
            sa.String(64),
            sa.ForeignKey("taxonomy_nodes.code", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("alias_vi", sa.String(200), nullable=True),
        sa.Column("alias_en", sa.String(200), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column(
            "effective_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "idx_taxonomy_aliases_canonical",
        "taxonomy_aliases",
        ["canonical_code"],
    )


def downgrade() -> None:
    op.drop_index("idx_taxonomy_aliases_canonical", table_name="taxonomy_aliases")
    op.drop_table("taxonomy_aliases")

    op.drop_index("idx_taxonomy_nodes_active", table_name="taxonomy_nodes")
    op.drop_index("idx_taxonomy_nodes_level_parent", table_name="taxonomy_nodes")
    op.drop_table("taxonomy_nodes")
