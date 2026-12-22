"""Phase 12 Stage 1: Vietnam 2-tier administrative divisions (34 provinces -> wards), KCN & Residency.

Revision ID: 023_vn_admin_locations_and_residency
Revises: 022_ai_routing_and_user_agents
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "023_vn_locations_and_residency"
down_revision: str | Sequence[str] | None = "022_ai_routing_and_user_agents"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "vn_admin_provinces",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("short_name", sa.String(length=80), nullable=False),
        sa.Column("unit_type", sa.String(length=24), nullable=False),
        sa.Column("region", sa.String(length=16), nullable=False),
        sa.Column(
            "legacy_names",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column("center_lat", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("center_lng", sa.Numeric(precision=9, scale=6), nullable=True),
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
            "unit_type IN ('thanh_pho_tw', 'tinh')",
            name="ck_vn_admin_provinces_unit_type",
        ),
        sa.CheckConstraint(
            "region IN ('north', 'central', 'south')",
            name="ck_vn_admin_provinces_region",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_vn_admin_provinces_code"),
    )
    op.create_index(
        "idx_vn_admin_provinces_region_sort",
        "vn_admin_provinces",
        ["region", "sort_order"],
        unique=False,
    )

    op.create_table(
        "vn_admin_wards",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=24), nullable=False),
        sa.Column("province_code", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("unit_type", sa.String(length=16), nullable=False),
        sa.Column(
            "legacy_names",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column("center_lat", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("center_lng", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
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
            "unit_type IN ('phuong', 'xa', 'dac_khu')",
            name="ck_vn_admin_wards_unit_type",
        ),
        sa.ForeignKeyConstraint(
            ["province_code"], ["vn_admin_provinces.code"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_vn_admin_wards_code"),
    )
    op.create_index(
        "idx_vn_admin_wards_province_active",
        "vn_admin_wards",
        ["province_code", "is_active"],
        unique=False,
    )

    op.create_table(
        "vn_industrial_zones",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=48), nullable=False),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("province_code", sa.String(length=16), nullable=False),
        sa.Column("ward_code", sa.String(length=24), nullable=True),
        sa.Column("zone_type", sa.String(length=16), server_default=sa.text("'kcn'"), nullable=False),
        sa.Column(
            "metadata_json",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("center_lat", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("center_lng", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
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
            "zone_type IN ('kcn', 'kcx', 'khu_cnc', 'cum_cn')",
            name="ck_vn_industrial_zones_type",
        ),
        sa.ForeignKeyConstraint(
            ["province_code"], ["vn_admin_provinces.code"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["ward_code"], ["vn_admin_wards.code"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_vn_industrial_zones_code"),
    )
    op.create_index(
        "idx_vn_industrial_zones_province",
        "vn_industrial_zones",
        ["province_code", "is_active"],
        unique=False,
    )

    # Extend user_profiles backward-compatibly
    op.add_column("user_profiles", sa.Column("permanent_province_code", sa.String(length=16), nullable=True))
    op.add_column("user_profiles", sa.Column("permanent_ward_code", sa.String(length=24), nullable=True))
    op.add_column("user_profiles", sa.Column("permanent_street", sa.String(length=255), nullable=True))
    op.add_column(
        "user_profiles",
        sa.Column("same_as_permanent_address", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.add_column("user_profiles", sa.Column("temporary_province_code", sa.String(length=16), nullable=True))
    op.add_column("user_profiles", sa.Column("temporary_ward_code", sa.String(length=24), nullable=True))
    op.add_column("user_profiles", sa.Column("temporary_street", sa.String(length=255), nullable=True))
    op.add_column("user_profiles", sa.Column("preferred_industrial_zone_code", sa.String(length=48), nullable=True))
    op.add_column(
        "user_profiles",
        sa.Column("commute_radius_km", sa.SmallInteger(), server_default=sa.text("15"), nullable=False),
    )
    op.add_column(
        "user_profiles",
        sa.Column("open_to_work", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.add_column(
        "user_profiles",
        sa.Column("pdpl_recruitment_consent", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.add_column("user_profiles", sa.Column("pdpl_consent_at", sa.DateTime(timezone=True), nullable=True))

    op.create_foreign_key(
        "fk_user_profiles_permanent_province",
        "user_profiles",
        "vn_admin_provinces",
        ["permanent_province_code"],
        ["code"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_user_profiles_permanent_ward",
        "user_profiles",
        "vn_admin_wards",
        ["permanent_ward_code"],
        ["code"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_user_profiles_temporary_province",
        "user_profiles",
        "vn_admin_provinces",
        ["temporary_province_code"],
        ["code"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_user_profiles_temporary_ward",
        "user_profiles",
        "vn_admin_wards",
        ["temporary_ward_code"],
        ["code"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_user_profiles_preferred_kcn",
        "user_profiles",
        "vn_industrial_zones",
        ["preferred_industrial_zone_code"],
        ["code"],
        ondelete="SET NULL",
    )
    op.create_index(
        "idx_user_profiles_local_hiring",
        "user_profiles",
        ["open_to_work", "temporary_province_code", "temporary_ward_code"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_user_profiles_local_hiring", table_name="user_profiles")
    op.drop_constraint("fk_user_profiles_preferred_kcn", "user_profiles", type_="foreignkey")
    op.drop_constraint("fk_user_profiles_temporary_ward", "user_profiles", type_="foreignkey")
    op.drop_constraint("fk_user_profiles_temporary_province", "user_profiles", type_="foreignkey")
    op.drop_constraint("fk_user_profiles_permanent_ward", "user_profiles", type_="foreignkey")
    op.drop_constraint("fk_user_profiles_permanent_province", "user_profiles", type_="foreignkey")
    for col in [
        "pdpl_consent_at",
        "pdpl_recruitment_consent",
        "open_to_work",
        "commute_radius_km",
        "preferred_industrial_zone_code",
        "temporary_street",
        "temporary_ward_code",
        "temporary_province_code",
        "same_as_permanent_address",
        "permanent_street",
        "permanent_ward_code",
        "permanent_province_code",
    ]:
        op.drop_column("user_profiles", col)

    op.drop_index("idx_vn_industrial_zones_province", table_name="vn_industrial_zones")
    op.drop_table("vn_industrial_zones")
    op.drop_index("idx_vn_admin_wards_province_active", table_name="vn_admin_wards")
    op.drop_table("vn_admin_wards")
    op.drop_index("idx_vn_admin_provinces_region_sort", table_name="vn_admin_provinces")
    op.drop_table("vn_admin_provinces")
