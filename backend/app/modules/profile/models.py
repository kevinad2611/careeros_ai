import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAtMixin, TimestampMixin, UUIDPrimaryKeyMixin


class UserProfile(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "user_profiles"
    __table_args__ = (
        CheckConstraint(
            "preferred_locale IN ('vi', 'en')",
            name="ck_user_profiles_preferred_locale",
        ),
        Index(
            "idx_user_profiles_taxonomy",
            "industry_group_code",
            "industry_sector_code",
            "specialization_code",
            postgresql_where=text("specialization_code IS NOT NULL"),
        ),
        Index(
            "idx_user_profiles_local_hiring",
            "open_to_work",
            "temporary_province_code",
            "temporary_ward_code",
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    current_role: Mapped[str | None] = mapped_column(String(120), nullable=True)
    target_role: Mapped[str | None] = mapped_column(String(120), nullable=True)
    location: Mapped[str | None] = mapped_column(String(120), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    github_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    avatar_object_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    industry_group_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    industry_sector_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    specialization_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    completeness_score: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    preferred_locale: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
        default="vi",
        server_default=text("'vi'"),
    )
    bilingual_auto_translate_consent: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    career_goal_intent: Mapped[str | None] = mapped_column(String(32), nullable=True)
    primary_occupation_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="SET NULL"),
        nullable=True,
    )
    # ── Phase 12 Stage 1: Vietnam 2-tier Residence (Resolution 202/2025/QH15) & Local Matching ──
    permanent_province_code: Mapped[str | None] = mapped_column(
        String(16),
        ForeignKey("vn_admin_provinces.code", ondelete="SET NULL"),
        nullable=True,
    )
    permanent_ward_code: Mapped[str | None] = mapped_column(
        String(24),
        ForeignKey("vn_admin_wards.code", ondelete="SET NULL"),
        nullable=True,
    )
    permanent_street: Mapped[str | None] = mapped_column(String(255), nullable=True)
    same_as_permanent_address: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    temporary_province_code: Mapped[str | None] = mapped_column(
        String(16),
        ForeignKey("vn_admin_provinces.code", ondelete="SET NULL"),
        nullable=True,
    )
    temporary_ward_code: Mapped[str | None] = mapped_column(
        String(24),
        ForeignKey("vn_admin_wards.code", ondelete="SET NULL"),
        nullable=True,
    )
    temporary_street: Mapped[str | None] = mapped_column(String(255), nullable=True)
    preferred_industrial_zone_code: Mapped[str | None] = mapped_column(
        String(48),
        ForeignKey("vn_industrial_zones.code", ondelete="SET NULL"),
        nullable=True,
    )
    commute_radius_km: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=15,
        server_default=text("15"),
    )
    open_to_work: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    pdpl_recruitment_consent: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    pdpl_consent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class Experience(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "experiences"
    __table_args__ = (Index("idx_experiences_user_id", "user_id", "start_date"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    company: Mapped[str] = mapped_column(String(150), nullable=False)
    position: Mapped[str] = mapped_column(String(150), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_current: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=0,
        server_default=text("0"),
    )


class Education(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "educations"
    __table_args__ = (Index("idx_educations_user_id", "user_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    institution: Mapped[str] = mapped_column(String(200), nullable=False)
    degree: Mapped[str] = mapped_column(String(120), nullable=False)
    field_of_study: Mapped[str | None] = mapped_column(String(150), nullable=True)
    start_year: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    end_year: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)


class Certification(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "certifications"
    __table_args__ = (Index("idx_certifications_user_id", "user_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    issuer: Mapped[str] = mapped_column(String(150), nullable=False)
    issue_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    credential_url: Mapped[str | None] = mapped_column(String(500), nullable=True)


class Skill(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "skills"
    __table_args__ = (Index("idx_skills_normalized_name", "normalized_name"),)

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    category: Mapped[str | None] = mapped_column(String(64), nullable=True)


class UserSkill(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "user_skills"
    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_user_skills_user_skill"),
        Index("idx_user_skills_user_id", "user_id"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        nullable=False,
    )
    proficiency: Mapped[str] = mapped_column(String(20), nullable=False)
    years_of_experience: Mapped[Decimal] = mapped_column(
        Numeric(4, 1),
        nullable=False,
        default=Decimal("0.0"),
        server_default=text("0.0"),
    )
