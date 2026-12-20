import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAtMixin, TimestampMixin, UUIDPrimaryKeyMixin


class AIUsageLog(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "ai_usage_logs"
    __table_args__ = (
        Index("idx_ai_usage_user_month_status", "user_id", "billing_month", "status"),
        Index(
            "idx_ai_usage_user_month_billable",
            "user_id",
            "billing_month",
            "status",
            "billable",
        ),
        Index("idx_ai_usage_created", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    feature: Mapped[str] = mapped_column(String(48), nullable=False)
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    model: Mapped[str] = mapped_column(String(64), nullable=False)
    fallback_used: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    tokens: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    prompt_tokens: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    completion_tokens: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    cost: Mapped[Decimal] = mapped_column(
        Numeric(10, 6),
        nullable=False,
        default=Decimal("0"),
        server_default=text("0"),
    )
    latency_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    billing_month: Mapped[str] = mapped_column(String(7), nullable=False)
    billable: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)


class AIProviderCatalog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Dynamic database-driven catalog of AI Providers & Models (zero hardcoding in UI)."""

    __tablename__ = "ai_provider_catalog"
    __table_args__ = (
        CheckConstraint(
            "provider_type IN ('local', 'cloud')",
            name="ck_ai_provider_catalog_type",
        ),
        CheckConstraint(
            "protocol IN ('ollama_native', 'openai_compatible', "
            "'google_gemini', 'anthropic_messages')",
            name="ck_ai_provider_catalog_protocol",
        ),
        Index("idx_ai_provider_catalog_enabled_sort", "is_enabled", "sort_order"),
    )

    code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    provider_type: Mapped[str] = mapped_column(
        String(16), nullable=False, default="cloud", server_default=text("'cloud'")
    )
    protocol: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="openai_compatible",
        server_default=text("'openai_compatible'"),
    )
    default_base_url: Mapped[str] = mapped_column(String(300), nullable=False)
    requires_api_key: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    auth_header_hint: Mapped[str | None] = mapped_column(String(160), nullable=True)
    docs_url: Mapped[str | None] = mapped_column(String(300), nullable=True)
    description_vi: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    models_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    is_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    sort_order: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=10, server_default=text("10")
    )


class AIFeatureRoute(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Control Panel dynamic routing matrix per AIFeature (local_first vs cloud_deep)."""

    __tablename__ = "ai_feature_routes"
    __table_args__ = (
        CheckConstraint(
            "routing_tier IN ('local_first', 'cloud_deep')",
            name="ck_ai_feature_routes_tier",
        ),
        Index("idx_ai_feature_routes_tier", "routing_tier"),
    )

    feature_code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    display_name_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    display_name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    routing_tier: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="local_first",
        server_default=text("'local_first'"),
    )
    local_model: Mapped[str] = mapped_column(
        String(80), nullable=False, default="qwen2.5:7b", server_default=text("'qwen2.5:7b'")
    )
    cloud_provider_code: Mapped[str] = mapped_column(
        String(48), nullable=False, default="google", server_default=text("'google'")
    )
    cloud_model: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
        default="gemini-2.5-flash",
        server_default=text("'gemini-2.5-flash'"),
    )
    fallback_provider_code: Mapped[str] = mapped_column(
        String(48), nullable=False, default="anthropic", server_default=text("'anthropic'")
    )
    fallback_model: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
        default="claude-sonnet-4-20250514",
        server_default=text("'claude-sonnet-4-20250514'"),
    )
    timeout_seconds: Mapped[float] = mapped_column(
        Float, nullable=False, default=45.0, server_default=text("45.0")
    )
    is_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    updated_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )


class UserAIConfig(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Per-user optional BYOK AI configuration metadata (ZERO raw API keys stored in DB)."""

    __tablename__ = "user_ai_configs"
    __table_args__ = (
        CheckConstraint(
            "last_verify_status IN ('unverified', 'verified', 'failed')",
            name="ck_user_ai_configs_verify_status",
        ),
        Index("idx_user_ai_configs_enabled", "is_enabled"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    provider_code: Mapped[str] = mapped_column(
        String(48),
        ForeignKey("ai_provider_catalog.code", ondelete="RESTRICT"),
        nullable=False,
    )
    model_code: Mapped[str] = mapped_column(String(120), nullable=False)
    base_url_override: Mapped[str | None] = mapped_column(String(300), nullable=True)
    masked_key_preview: Mapped[str | None] = mapped_column(String(40), nullable=True)
    vault_file_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    prefer_local_ollama: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    last_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_verify_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="unverified",
        server_default=text("'unverified'"),
    )
