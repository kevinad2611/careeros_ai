import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class LocalizedContent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Versioned bilingual content store (vi source of truth -> en async translation)."""

    __tablename__ = "localized_content"
    __table_args__ = (
        UniqueConstraint(
            "entity_type",
            "entity_id",
            "field_name",
            "locale",
            name="uq_localized_content_entity_field_locale",
        ),
        CheckConstraint("locale IN ('vi', 'en')", name="ck_localized_content_locale"),
        CheckConstraint(
            "translation_status IN ('pending', 'ready', 'stale', 'failed', 'needs_review')",
            name="ck_localized_content_status",
        ),
        Index("idx_localized_content_lookup", "entity_type", "entity_id", "locale"),
    )

    entity_type: Mapped[str] = mapped_column(String(48), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    field_name: Mapped[str] = mapped_column(String(64), nullable=False)
    locale: Mapped[str] = mapped_column(String(8), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    source_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    translation_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="ready",
        server_default=text("'ready'"),
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class TranslationJob(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Async translation job queue with retry tracking and consent enforcement."""

    __tablename__ = "translation_jobs"
    __table_args__ = (
        CheckConstraint("source_locale IN ('vi', 'en')", name="ck_translation_jobs_src_locale"),
        CheckConstraint("target_locale IN ('vi', 'en')", name="ck_translation_jobs_tgt_locale"),
        CheckConstraint(
            "status IN ('pending', 'ready', 'stale', 'failed', 'needs_review')",
            name="ck_translation_jobs_status",
        ),
        Index("idx_translation_jobs_status_created", "status", "created_at"),
        Index("idx_translation_jobs_entity", "entity_type", "entity_id", "field_name"),
    )

    entity_type: Mapped[str] = mapped_column(String(48), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    field_name: Mapped[str] = mapped_column(String(64), nullable=False)
    source_locale: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
        default="vi",
        server_default=text("'vi'"),
    )
    target_locale: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
        default="en",
        server_default=text("'en'"),
    )
    source_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    max_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=3,
        server_default=text("3"),
    )
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_sensitive: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    requested_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
