"""SQLAlchemy models for Employer Accounts (KYC) & Consent-Gated Interview Invitations."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class EmployerAccount(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Verified local factory / enterprise / workshop account for regional hiring."""

    __tablename__ = "employer_accounts"
    __table_args__ = (
        CheckConstraint(
            "business_type IN ('factory', 'enterprise', 'workshop', "
            "'logistics_warehouse', 'service_retail')",
            name="ck_employer_accounts_business_type",
        ),
        CheckConstraint(
            "kyc_status IN ('draft', 'pending', 'verified', 'rejected', 'suspended')",
            name="ck_employer_accounts_kyc_status",
        ),
        Index("idx_employer_accounts_kyc_province", "kyc_status", "province_code"),
    )

    owner_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    company_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    tax_code: Mapped[str | None] = mapped_column(String(32), unique=True, nullable=True)
    legal_representative: Mapped[str | None] = mapped_column(String(150), nullable=True)
    business_sector: Mapped[str | None] = mapped_column(String(200), nullable=True)
    business_type: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="factory",
        server_default=text("'factory'"),
    )
    contact_person: Mapped[str] = mapped_column(String(120), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(24), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(160), nullable=False)
    province_code: Mapped[str | None] = mapped_column(
        String(16),
        ForeignKey("vn_admin_provinces.code", ondelete="SET NULL"),
        nullable=True,
    )
    ward_code: Mapped[str | None] = mapped_column(
        String(24),
        ForeignKey("vn_admin_wards.code", ondelete="SET NULL"),
        nullable=True,
    )
    industrial_zone_code: Mapped[str | None] = mapped_column(
        String(48),
        ForeignKey("vn_industrial_zones.code", ondelete="SET NULL"),
        nullable=True,
    )
    street_address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    kyc_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    kyc_notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    gpkd_file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    gpkd_object_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    kyc_verification_method: Mapped[str | None] = mapped_column(String(32), nullable=True)
    kyc_ocr_result: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    kyc_match_report: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    verified_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class EmployerJobPosting(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Structured job posting with Labor Code 2019 benefits & criteria for exact matching."""

    __tablename__ = "employer_job_postings"
    __table_args__ = (
        CheckConstraint(
            "worker_tier IN ('unskilled_general', 'skilled_trade', "
            "'multi_skilled', 'formal_professional')",
            name="ck_employer_job_postings_worker_tier",
        ),
        CheckConstraint(
            "status IN ('open', 'paused', 'closed')",
            name="ck_employer_job_postings_status",
        ),
        Index("idx_employer_job_postings_emp_status", "employer_id", "status"),
        Index(
            "idx_employer_job_postings_province_tier",
            "province_code",
            "worker_tier",
            "status",
        ),
    )

    employer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    worker_tier: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="unskilled_general",
        server_default=text("'unskilled_general'"),
    )
    position_level: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        default="Công nhân / Nhân viên",
        server_default=text("'Công nhân / Nhân viên'"),
    )
    job_description: Mapped[str] = mapped_column(Text, nullable=False)
    requirements_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    work_schedule_types: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    statutory_benefits: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    extra_benefits: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    salary_min_vnd: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_max_vnd: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_negotiable: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    headcount: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    required_skills: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    required_licenses: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    min_years_exp: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    max_distance_km: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=25,
        server_default=text("25"),
    )
    province_code: Mapped[str | None] = mapped_column(
        String(16),
        ForeignKey("vn_admin_provinces.code", ondelete="SET NULL"),
        nullable=True,
    )
    ward_code: Mapped[str | None] = mapped_column(
        String(24),
        ForeignKey("vn_admin_wards.code", ondelete="SET NULL"),
        nullable=True,
    )
    industrial_zone_code: Mapped[str | None] = mapped_column(
        String(48),
        ForeignKey("vn_industrial_zones.code", ondelete="SET NULL"),
        nullable=True,
    )
    work_address_detail: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="open",
        server_default=text("'open'"),
    )


class InterviewInvitation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Consent-gated interview invitation between a verified Employer and an open_to_work Worker."""

    __tablename__ = "interview_invitations"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'accepted', 'declined', 'interviewed', "
            "'hired', 'employment_ended', 'rejected', 'revoked')",
            name="ck_interview_invitations_status",
        ),
        Index("idx_interview_invitations_employer_status", "employer_id", "status"),
        Index("idx_interview_invitations_candidate_status", "candidate_user_id", "status"),
    )

    employer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    job_posting_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employer_job_postings.id", ondelete="SET NULL"),
        nullable=True,
    )
    candidate_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    position_title: Mapped[str] = mapped_column(String(160), nullable=False)
    salary_offer_text: Mapped[str] = mapped_column(String(120), nullable=False)
    shift_info: Mapped[str | None] = mapped_column(String(160), nullable=True)
    interview_location: Mapped[str] = mapped_column(String(255), nullable=False)
    interview_time_text: Mapped[str] = mapped_column(String(120), nullable=False)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    contact_shared: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    responded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    candidate_note: Mapped[str | None] = mapped_column(String(300), nullable=True)
    start_work_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_work_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    linked_experience_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )
    reported_scam: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )


class EmployerB2BPlan(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Dynamic B2B recruitment plans (per-post, candidate pack, day/week/month/quarter/year)."""

    __tablename__ = "employer_b2b_plans"
    __table_args__ = (
        CheckConstraint(
            "billing_model IN ('per_post', 'per_candidate_pack', 'daily', "
            "'weekly', 'monthly', 'quarterly', 'yearly')",
            name="ck_employer_b2b_plans_model",
        ),
        CheckConstraint("price_vnd > 0", name="ck_employer_b2b_plans_price_pos"),
    )

    code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    name_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    description_vi: Mapped[str] = mapped_column(String(400), nullable=False)
    billing_model: Mapped[str] = mapped_column(String(32), nullable=False)
    price_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_days: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    job_post_credits: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    candidate_search_credits: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    sort_order: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=0, server_default=text("0")
    )


class EmployerWallet(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Real-time B2B credit wallet enforcing paid job postings & candidate invitations."""

    __tablename__ = "employer_wallets"
    __table_args__ = (
        CheckConstraint("job_post_credits >= 0", name="ck_employer_wallets_job_credits_nonneg"),
        CheckConstraint("candidate_credits >= 0", name="ck_employer_wallets_cand_credits_nonneg"),
    )

    employer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employer_accounts.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    job_post_credits: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    candidate_credits: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    active_plan_code: Mapped[str | None] = mapped_column(String(48), nullable=True)
    active_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class EmployerB2BOrder(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Audit-ready B2B order ledger for payOS VietQR / bank transfer reconciliation."""

    __tablename__ = "employer_b2b_orders"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'paid', 'cancelled', 'expired')",
            name="ck_employer_b2b_orders_status",
        ),
        Index("idx_employer_b2b_orders_emp_status", "employer_id", "status"),
    )

    order_code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    employer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    plan_code: Mapped[str] = mapped_column(String(48), nullable=False)
    billing_model: Mapped[str] = mapped_column(String(32), nullable=False)
    amount_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    job_post_credits: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    candidate_credits: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    duration_days: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    payment_method: Mapped[str] = mapped_column(
        String(32), nullable=False, default="payos_vietqr", server_default=text("'payos_vietqr'")
    )
    payment_ref: Mapped[str] = mapped_column(String(64), nullable=False)
    checkout_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    qr_code_data: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="pending", server_default=text("'pending'")
    )
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )


class EmployerMember(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Strict 1-tenant membership & 5-tier hierarchical RBAC for Employer organization users."""

    __tablename__ = "employer_members"
    __table_args__ = (
        CheckConstraint(
            "role IN ('owner', 'hr_admin', 'recruiter', 'hiring_manager', 'interviewer')",
            name="ck_employer_members_role",
        ),
        Index("idx_employer_members_emp_active", "employer_id", "is_active"),
    )

    employer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employer_accounts.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    role: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="recruiter",
        server_default=text("'recruiter'"),
    )
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    invited_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
