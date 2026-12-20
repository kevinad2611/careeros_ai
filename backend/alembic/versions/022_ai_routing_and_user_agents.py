"""Add dynamic AI Provider Catalog, Feature Routing Matrix, and Per-User BYOK Config metadata.

Revision ID: 022_ai_routing_and_user_agents
Revises: 021_career_governance_reviews
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "022_ai_routing_and_user_agents"
down_revision: str | Sequence[str] | None = "021_career_governance_reviews"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ai_provider_catalog",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("code", sa.String(length=48), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column(
            "provider_type",
            sa.String(length=16),
            nullable=False,
            server_default=sa.text("'cloud'"),
        ),
        sa.Column(
            "protocol",
            sa.String(length=32),
            nullable=False,
            server_default=sa.text("'openai_compatible'"),
        ),
        sa.Column("default_base_url", sa.String(length=300), nullable=False),
        sa.Column(
            "requires_api_key",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
        sa.Column("auth_header_hint", sa.String(length=160), nullable=True),
        sa.Column("docs_url", sa.String(length=300), nullable=True),
        sa.Column("description_vi", sa.Text(), nullable=True),
        sa.Column("description_en", sa.Text(), nullable=True),
        sa.Column(
            "models_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "is_enabled",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
        sa.Column(
            "sort_order",
            sa.SmallInteger(),
            nullable=False,
            server_default=sa.text("10"),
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
        sa.UniqueConstraint("code", name="uq_ai_provider_catalog_code"),
        sa.CheckConstraint(
            "provider_type IN ('local', 'cloud')",
            name="ck_ai_provider_catalog_type",
        ),
        sa.CheckConstraint(
            "protocol IN ('ollama_native', 'openai_compatible', "
            "'google_gemini', 'anthropic_messages')",
            name="ck_ai_provider_catalog_protocol",
        ),
    )
    op.create_index(
        "idx_ai_provider_catalog_enabled_sort",
        "ai_provider_catalog",
        ["is_enabled", "sort_order"],
    )

    op.create_table(
        "ai_feature_routes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("feature_code", sa.String(length=48), nullable=False),
        sa.Column("display_name_vi", sa.String(length=160), nullable=False),
        sa.Column("display_name_en", sa.String(length=160), nullable=False),
        sa.Column(
            "routing_tier",
            sa.String(length=24),
            nullable=False,
            server_default=sa.text("'local_first'"),
        ),
        sa.Column(
            "local_model",
            sa.String(length=80),
            nullable=False,
            server_default=sa.text("'qwen2.5:7b'"),
        ),
        sa.Column(
            "cloud_provider_code",
            sa.String(length=48),
            nullable=False,
            server_default=sa.text("'google'"),
        ),
        sa.Column(
            "cloud_model",
            sa.String(length=80),
            nullable=False,
            server_default=sa.text("'gemini-2.5-flash'"),
        ),
        sa.Column(
            "fallback_provider_code",
            sa.String(length=48),
            nullable=False,
            server_default=sa.text("'anthropic'"),
        ),
        sa.Column(
            "fallback_model",
            sa.String(length=80),
            nullable=False,
            server_default=sa.text("'claude-sonnet-4-20250514'"),
        ),
        sa.Column(
            "timeout_seconds",
            sa.Float(),
            nullable=False,
            server_default=sa.text("45.0"),
        ),
        sa.Column(
            "is_enabled",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
        sa.Column(
            "updated_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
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
        sa.UniqueConstraint("feature_code", name="uq_ai_feature_routes_code"),
        sa.CheckConstraint(
            "routing_tier IN ('local_first', 'cloud_deep')",
            name="ck_ai_feature_routes_tier",
        ),
    )
    op.create_index("idx_ai_feature_routes_tier", "ai_feature_routes", ["routing_tier"])

    op.create_table(
        "user_ai_configs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "provider_code",
            sa.String(length=48),
            sa.ForeignKey("ai_provider_catalog.code", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("model_code", sa.String(length=120), nullable=False),
        sa.Column("base_url_override", sa.String(length=300), nullable=True),
        sa.Column("masked_key_preview", sa.String(length=40), nullable=True),
        sa.Column("vault_file_name", sa.String(length=120), nullable=True),
        sa.Column(
            "is_enabled",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
        sa.Column(
            "prefer_local_ollama",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "last_verify_status",
            sa.String(length=24),
            nullable=False,
            server_default=sa.text("'unverified'"),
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
        sa.UniqueConstraint("user_id", name="uq_user_ai_configs_user_id"),
        sa.CheckConstraint(
            "last_verify_status IN ('unverified', 'verified', 'failed')",
            name="ck_user_ai_configs_verify_status",
        ),
    )
    op.create_index("idx_user_ai_configs_enabled", "user_ai_configs", ["is_enabled"])


def downgrade() -> None:
    op.drop_index("idx_user_ai_configs_enabled", table_name="user_ai_configs")
    op.drop_table("user_ai_configs")
    op.drop_index("idx_ai_feature_routes_tier", table_name="ai_feature_routes")
    op.drop_table("ai_feature_routes")
    op.drop_index("idx_ai_provider_catalog_enabled_sort", table_name="ai_provider_catalog")
    op.drop_table("ai_provider_catalog")
