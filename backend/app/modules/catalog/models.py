import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlanVersion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Immutable versioned commercial plan (draft -> pending_approval -> published -> archived)."""

    __tablename__ = "plan_versions"
    __table_args__ = (
        UniqueConstraint("plan_code", "version_number", name="uq_plan_versions_code_ver"),
        CheckConstraint(
            "status IN ('draft', 'pending_approval', 'published', 'archived')",
            name="ck_plan_versions_status",
        ),
        CheckConstraint(
            "billing_type IN ('free', 'one_time', 'recurring')",
            name="ck_plan_versions_billing_type",
        ),
        CheckConstraint("price_vnd >= 0", name="ck_plan_versions_price_non_negative"),
        CheckConstraint(
            "duration_days IS NULL OR duration_days > 0",
            name="ck_plan_versions_duration_positive",
        ),
        Index("idx_plan_versions_code_status", "plan_code", "status"),
    )

    plan_code: Mapped[str] = mapped_column(String(48), nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="draft",
        server_default=text("'draft'"),
    )
    name_vi: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    description_vi: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    billing_type: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="one_time",
        server_default=text("'one_time'"),
    )
    price_vnd: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="VND",
        server_default=text("'VND'"),
    )
    duration_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ai_quota_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_featured: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    effective_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    submitted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    approved_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    change_reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class PlanEntitlement(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Centralized feature entitlement and quota definition attached to a PlanVersion."""

    __tablename__ = "plan_entitlements"
    __table_args__ = (
        UniqueConstraint("plan_version_id", "feature_key", name="uq_plan_entitlements_ver_feat"),
        Index("idx_plan_entitlements_version", "plan_version_id"),
    )

    plan_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("plan_versions.id", ondelete="CASCADE"),
        nullable=False,
    )
    feature_key: Mapped[str] = mapped_column(String(64), nullable=False)
    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    quota_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    quota_period: Mapped[str | None] = mapped_column(String(24), nullable=True)


class QuotaReservation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Idempotent AI quota reservation preventing double deduction on retries/concurrency."""

    __tablename__ = "quota_reservations"
    __table_args__ = (
        UniqueConstraint("user_id", "idempotency_key", name="uq_quota_reservations_user_key"),
        CheckConstraint(
            "status IN ('reserved', 'committed', 'released')",
            name="ck_quota_reservations_status",
        ),
        Index("idx_quota_reservations_user_month", "user_id", "billing_month", "status"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    idempotency_key: Mapped[str] = mapped_column(String(128), nullable=False)
    feature: Mapped[str] = mapped_column(String(48), nullable=False)
    billing_month: Mapped[str] = mapped_column(String(7), nullable=False)
    units: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="reserved",
        server_default=text("'reserved'"),
    )
