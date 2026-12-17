import uuid
from datetime import date, datetime
from typing import Any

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
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAtMixin, TimestampMixin, UUIDPrimaryKeyMixin


class CareerOccupation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "career_occupations"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'in_review', 'published', 'archived')",
            name="ck_career_occupations_status",
        ),
        CheckConstraint(
            "verification_status IN ('unverified', 'pending_review', 'verified')",
            name="ck_career_occupations_verification_status",
        ),
        Index("idx_career_occupations_status", "status"),
    )

    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    summary_vi: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="draft", server_default=text("'draft'")
    )
    verification_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="unverified",
        server_default=text("'unverified'"),
    )
    version: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, server_default=text("1")
    )
    is_regulated: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    profile_config_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    rubric_config_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    glossary_json: Mapped[list[str]] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class OccupationSpecialization(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "occupation_specializations"
    __table_args__ = (
        UniqueConstraint(
            "occupation_id",
            "specialization_node_id",
            name="uq_occupation_specialization_pair",
        ),
        Index("idx_occupation_spec_node", "specialization_node_id"),
    )

    occupation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="CASCADE"),
        nullable=False,
    )
    specialization_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("taxonomy_nodes.id", ondelete="RESTRICT"),
        nullable=False,
    )
    is_primary: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )


class OccupationSource(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "occupation_sources"

    occupation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="CASCADE"),
        nullable=False,
    )
    source_framework: Mapped[str] = mapped_column(String(64), nullable=False)
    source_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class JobRole(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "job_roles"
    __table_args__ = (
        CheckConstraint(
            "career_track IN ('ic', 'management', 'craft', 'academic', 'entrepreneurial')",
            name="ck_job_roles_career_track",
        ),
    )

    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    career_track: Mapped[str] = mapped_column(
        String(32), nullable=False, default="ic", server_default=text("'ic'")
    )
    description_vi: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)


class JobLevel(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "job_levels"
    __table_args__ = (
        CheckConstraint(
            "skill_stage IN ('entry_unskilled', 'skilled_worker', 'junior', 'mid', "
            "'senior', 'lead', 'manager', 'director', 'executive')",
            name="ck_job_levels_skill_stage",
        ),
    )

    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name_vi: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    rank_order: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=1, server_default=text("1")
    )
    skill_stage: Mapped[str] = mapped_column(String(32), nullable=False)


class OccupationRole(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "occupation_roles"
    __table_args__ = (
        UniqueConstraint(
            "occupation_id",
            "job_role_id",
            "job_level_id",
            name="uq_occupation_role_level",
        ),
    )

    occupation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="CASCADE"),
        nullable=False,
    )
    job_role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_roles.id", ondelete="RESTRICT"),
        nullable=False,
    )
    job_level_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_levels.id", ondelete="RESTRICT"),
        nullable=False,
    )
    is_entry_point: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )


class CareerUserPosition(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "career_user_positions"
    __table_args__ = (
        CheckConstraint(
            "employment_status IN ('unemployed', 'employed', "
            "'self_employed', 'freelance', 'student')",
            name="ck_career_user_positions_employment",
        ),
        CheckConstraint(
            "education_status IN ('none', 'high_school', 'vocational', 'student', "
            "'associate', 'bachelor', 'master', 'doctorate')",
            name="ck_career_user_positions_education",
        ),
        Index("idx_career_user_positions_user_current", "user_id", "is_current"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    occupation_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="SET NULL"),
        nullable=True,
    )
    job_role_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_roles.id", ondelete="SET NULL"),
        nullable=True,
    )
    job_level_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_levels.id", ondelete="SET NULL"),
        nullable=True,
    )
    custom_title: Mapped[str | None] = mapped_column(String(160), nullable=True)
    employment_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="employed", server_default=text("'employed'")
    )
    education_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="none", server_default=text("'none'")
    )
    is_current: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    started_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    ended_at: Mapped[date | None] = mapped_column(Date, nullable=True)


class SkillRubric(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "skill_rubrics"

    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(
        String(48), nullable=False, default="core", server_default=text("'core'")
    )
    rubric_levels_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )


class RoleSkill(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "role_skills"
    __table_args__ = (
        UniqueConstraint("occupation_role_id", "skill_rubric_id", name="uq_role_skills_pair"),
        CheckConstraint(
            "importance IN ('core', 'optional', 'regulatory')",
            name="ck_role_skills_importance",
        ),
        CheckConstraint("target_level BETWEEN 1 AND 5", name="ck_role_skills_target_level"),
    )

    occupation_role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("occupation_roles.id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_rubric_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("skill_rubrics.id", ondelete="RESTRICT"),
        nullable=False,
    )
    importance: Mapped[str] = mapped_column(
        String(24), nullable=False, default="core", server_default=text("'core'")
    )
    target_level: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=2, server_default=text("2")
    )


class CareerPathVersion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "career_path_versions"
    __table_args__ = (
        UniqueConstraint("occupation_id", "version", name="uq_career_path_versions_occ_ver"),
        CheckConstraint(
            "status IN ('draft', 'in_review', 'published', 'archived')",
            name="ck_career_path_versions_status",
        ),
        Index("idx_career_path_versions_occ", "occupation_id"),
    )

    occupation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="CASCADE"),
        nullable=False,
    )
    version: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, server_default=text("1")
    )
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="draft", server_default=text("'draft'")
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class CareerPathNode(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "career_path_nodes"
    __table_args__ = (
        CheckConstraint(
            "track_type IN ('ic', 'management', 'craft', 'academic', 'entrepreneurial')",
            name="ck_career_path_nodes_track",
        ),
        Index("idx_career_path_nodes_version", "path_version_id"),
    )

    path_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_path_versions.id", ondelete="CASCADE"),
        nullable=False,
    )
    occupation_role_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("occupation_roles.id", ondelete="RESTRICT"),
        nullable=True,
    )
    label_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    label_en: Mapped[str] = mapped_column(String(160), nullable=False)
    track_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="ic", server_default=text("'ic'")
    )
    pos_x: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    pos_y: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))


class CareerPathEdge(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "career_path_edges"
    __table_args__ = (
        CheckConstraint("from_node_id <> to_node_id", name="ck_career_path_edges_no_self_loop"),
        CheckConstraint(
            "edge_type IN ('promotion', 'lateral', 'pivot')",
            name="ck_career_path_edges_type",
        ),
        UniqueConstraint(
            "path_version_id", "from_node_id", "to_node_id", name="uq_career_path_edges_pair"
        ),
        Index("idx_career_path_edges_version", "path_version_id"),
    )

    path_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_path_versions.id", ondelete="CASCADE"),
        nullable=False,
    )
    from_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_path_nodes.id", ondelete="CASCADE"),
        nullable=False,
    )
    to_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_path_nodes.id", ondelete="CASCADE"),
        nullable=False,
    )
    edge_type: Mapped[str] = mapped_column(
        String(24), nullable=False, default="promotion", server_default=text("'promotion'")
    )


class TransitionRequirement(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "transition_requirements"
    __table_args__ = (
        CheckConstraint("min_months >= 0", name="ck_transition_req_min_months"),
    )

    edge_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_path_edges.id", ondelete="CASCADE"),
        nullable=False,
    )
    min_months: Mapped[int] = mapped_column(
        Integer, nullable=False, default=12, server_default=text("12")
    )
    required_skills_json: Mapped[list[str]] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    required_evidence_json: Mapped[list[str]] = mapped_column(
        JSONB, nullable=False, default=list, server_default=text("'[]'::jsonb")
    )
    notes_vi: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes_en: Mapped[str | None] = mapped_column(Text, nullable=True)


class RegulatoryRule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "regulatory_rules"
    __table_args__ = (
        CheckConstraint(
            "verification_status IN ('unverified', 'pending_review', 'verified')",
            name="ck_regulatory_rules_verification",
        ),
        Index("idx_regulatory_rules_occ", "occupation_id"),
    )

    occupation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="CASCADE"),
        nullable=False,
    )
    jurisdiction: Mapped[str] = mapped_column(
        String(16), nullable=False, default="VN", server_default=text("'VN'")
    )
    license_name_vi: Mapped[str] = mapped_column(String(200), nullable=False)
    license_name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    issuing_authority: Mapped[str | None] = mapped_column(String(200), nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="unverified",
        server_default=text("'unverified'"),
    )
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)


class CareerDataReview(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "career_data_reviews"
    __table_args__ = (
        CheckConstraint(
            "entity_type IN ('career_occupation', 'career_path_version', "
            "'regulatory_rule', 'salary_benchmark')",
            name="ck_career_data_reviews_entity_type",
        ),
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="ck_career_data_reviews_status",
        ),
        CheckConstraint(
            "reviewer_id IS NULL OR reviewer_id <> submitter_id",
            name="ck_career_data_reviews_two_person",
        ),
        Index("idx_career_data_reviews_status", "status"),
        Index("idx_career_data_reviews_entity", "entity_type", "entity_id"),
    )

    entity_type: Mapped[str] = mapped_column(String(48), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    submitter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="pending", server_default=text("'pending'")
    )
    checklist_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default=text("'{}'::jsonb")
    )
    submit_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SalaryBenchmark(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "salary_benchmarks"
    __table_args__ = (
        CheckConstraint(
            "p25_monthly >= 0 AND p50_monthly >= p25_monthly AND p75_monthly >= p50_monthly",
            name="ck_salary_benchmarks_percentiles",
        ),
        CheckConstraint(
            "verification_status IN ('unverified', 'pending_review', 'verified')",
            name="ck_salary_benchmarks_verification",
        ),
        Index("idx_salary_benchmarks_occ", "occupation_id"),
    )

    occupation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_occupations.id", ondelete="CASCADE"),
        nullable=False,
    )
    job_level_code: Mapped[str] = mapped_column(String(64), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(
        String(16), nullable=False, default="VN", server_default=text("'VN'")
    )
    currency: Mapped[str] = mapped_column(
        String(8), nullable=False, default="VND", server_default=text("'VND'")
    )
    p25_monthly: Mapped[int] = mapped_column(Integer, nullable=False)
    p50_monthly: Mapped[int] = mapped_column(Integer, nullable=False)
    p75_monthly: Mapped[int] = mapped_column(Integer, nullable=False)
    source_name: Mapped[str] = mapped_column(String(200), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    sample_year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    verification_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="unverified",
        server_default=text("'unverified'"),
    )
