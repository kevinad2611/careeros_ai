"""SQLAlchemy model for Worker Dossier (Phase 12 Stage 2 — Blue-collar & Labor Contract Ready)."""

import uuid
from datetime import date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class WorkerDossier(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Structured practical & legal job dossier for all 4 worker tiers (zero plaintext CCCD)."""

    __tablename__ = "worker_dossiers"
    __table_args__ = (
        CheckConstraint(
            "worker_tier IN ('unskilled_general', 'skilled_trade', "
            "'multi_skilled', 'formal_professional')",
            name="ck_worker_dossiers_tier",
        ),
        CheckConstraint(
            "availability_status IN ('immediate', 'within_7_days', 'within_30_days', 'negotiable')",
            name="ck_worker_dossiers_availability",
        ),
        CheckConstraint(
            "gender IS NULL OR gender IN ('male', 'female', 'other')",
            name="ck_worker_dossiers_gender",
        ),
        Index("idx_worker_dossiers_tier_avail", "worker_tier", "availability_status"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    worker_tier: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="unskilled_general",
        server_default=text("'unskilled_general'"),
    )
    phone_number: Mapped[str | None] = mapped_column(String(24), nullable=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    gender: Mapped[str | None] = mapped_column(String(16), nullable=True)
    ethnicity: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        default="Kinh",
        server_default=text("'Kinh'"),
    )
    education_level: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="thpt",
        server_default=text("'thpt'"),
    )
    shift_preferences: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    availability_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="immediate",
        server_default=text("'immediate'"),
    )
    expected_salary_vnd: Mapped[int | None] = mapped_column(Integer, nullable=True)
    licenses_and_certs: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    practical_skills: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    years_practical_exp: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    health_status_note: Mapped[str | None] = mapped_column(String(120), nullable=True)
    desired_job_note: Mapped[str | None] = mapped_column(String(300), nullable=True)

    # Encrypted CCCD Vault metadata (Option A — plaintext CCCD is NEVER stored in PostgreSQL)
    has_cccd_vault: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    cccd_masked_preview: Mapped[str | None] = mapped_column(String(32), nullable=True)
    cccd_vault_file_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    cccd_issue_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    cccd_issue_place: Mapped[str | None] = mapped_column(String(160), nullable=True)
