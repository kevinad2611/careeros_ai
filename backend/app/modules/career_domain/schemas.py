import uuid
from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

CareerGoalIntent = Literal["find_job", "grow_current", "switch_career", "exploring"]
EmploymentStatus = Literal["unemployed", "employed", "self_employed", "freelance", "student"]
EducationStatus = Literal[
    "none",
    "high_school",
    "vocational",
    "student",
    "associate",
    "bachelor",
    "master",
    "doctorate",
]


class OccupationItem(BaseModel):
    id: uuid.UUID | None = None
    code: str
    name_vi: str
    name_en: str
    summary_vi: str | None = None
    summary_en: str | None = None
    status: str = "draft"
    verification_status: str = "unverified"
    version: int = 1
    is_regulated: bool = False
    profile_config_json: dict[str, Any] = Field(default_factory=dict)
    rubric_config_json: dict[str, Any] = Field(default_factory=dict)
    glossary_json: list[str] = Field(default_factory=list)
    updated_at: datetime | None = None


class OccupationListResponse(BaseModel):
    items: list[OccupationItem]
    total: int
    page: int
    page_size: int


class CreateOccupationDraftRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., min_length=2, max_length=80, pattern=r"^[a-z0-9][a-z0-9-]{1,79}$")
    name_vi: str = Field(..., min_length=2, max_length=160)
    name_en: str = Field(..., min_length=2, max_length=160)
    summary_vi: str | None = Field(default=None, max_length=1000)
    summary_en: str | None = Field(default=None, max_length=1000)
    is_regulated: bool = False
    specialization_node_ids: list[uuid.UUID] = Field(default_factory=list)
    profile_config_json: dict[str, Any] = Field(default_factory=dict)
    rubric_config_json: dict[str, Any] = Field(default_factory=dict)
    glossary_json: list[str] = Field(default_factory=list)
    reason: str = Field(..., min_length=5, max_length=500)


class UpdateOccupationDraftRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int = Field(..., ge=1)
    name_vi: str | None = Field(default=None, min_length=2, max_length=160)
    name_en: str | None = Field(default=None, min_length=2, max_length=160)
    summary_vi: str | None = Field(default=None, max_length=1000)
    summary_en: str | None = Field(default=None, max_length=1000)
    is_regulated: bool | None = None
    profile_config_json: dict[str, Any] | None = None
    rubric_config_json: dict[str, Any] | None = None
    glossary_json: list[str] | None = None
    reason: str = Field(..., min_length=5, max_length=500)


CareerTrack = Literal["ic", "management", "craft", "academic", "entrepreneurial"]


class JobRoleItem(BaseModel):
    id: uuid.UUID | None = None
    code: str
    name_vi: str
    name_en: str
    career_track: str
    description_vi: str | None = None
    description_en: str | None = None
    linked_occupation_codes: list[str] = Field(default_factory=list)


class CreateJobRoleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., min_length=2, max_length=80, pattern=r"^[a-z0-9][a-z0-9_-]{1,79}$")
    name_vi: str = Field(..., min_length=2, max_length=160)
    name_en: str = Field(..., min_length=2, max_length=160)
    career_track: CareerTrack = "ic"
    description_vi: str | None = Field(default=None, max_length=1000)
    description_en: str | None = Field(default=None, max_length=1000)
    occupation_codes: list[str] = Field(default_factory=list)
    reason: str = Field(..., min_length=5, max_length=500)


class UpdateJobRoleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name_vi: str | None = Field(default=None, min_length=2, max_length=160)
    name_en: str | None = Field(default=None, min_length=2, max_length=160)
    career_track: CareerTrack | None = None
    description_vi: str | None = Field(default=None, max_length=1000)
    description_en: str | None = Field(default=None, max_length=1000)
    occupation_codes: list[str] | None = None
    reason: str = Field(..., min_length=5, max_length=500)


class JobLevelItem(BaseModel):
    id: uuid.UUID | None = None
    code: str
    name_vi: str
    name_en: str
    rank_order: int
    skill_stage: str


class UpsertUserPositionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    career_goal_intent: CareerGoalIntent | None = None
    occupation_id: uuid.UUID | None = None
    job_role_id: uuid.UUID | None = None
    job_level_id: uuid.UUID | None = None
    custom_title: str | None = Field(default=None, max_length=160)
    employment_status: EmploymentStatus = "employed"
    education_status: EducationStatus = "none"
    started_at: date | None = None


class UserPositionItem(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    occupation_id: uuid.UUID | None = None
    job_role_id: uuid.UUID | None = None
    job_level_id: uuid.UUID | None = None
    custom_title: str | None = None
    employment_status: str
    education_status: str
    is_current: bool
    started_at: date | None = None
    ended_at: date | None = None
    created_at: datetime


EdgeType = Literal["promotion", "lateral", "pivot"]


class CareerPathNodeItem(BaseModel):
    id: str
    label_vi: str
    label_en: str
    track_type: str
    pos_x: int = 0
    pos_y: int = 0


class CareerPathEdgeItem(BaseModel):
    id: str
    from_node_id: str
    to_node_id: str
    edge_type: EdgeType
    min_months: int = 12
    required_skills: list[str] = Field(default_factory=list)
    required_evidence: list[str] = Field(default_factory=list)
    notes_vi: str | None = None
    notes_en: str | None = None


class RegulatoryRuleItem(BaseModel):
    id: str | None = None
    jurisdiction: str = "VN"
    license_name_vi: str
    license_name_en: str
    issuing_authority: str | None = None
    verification_status: str = "unverified"
    source_url: str | None = None


class CareerPathGraphResponse(BaseModel):
    occupation_code: str
    path_version_id: str | None = None
    version: int = 1
    status: str = "draft"
    nodes: list[CareerPathNodeItem] = Field(default_factory=list)
    edges: list[CareerPathEdgeItem] = Field(default_factory=list)
    regulatory_rules: list[RegulatoryRuleItem] = Field(default_factory=list)


class CreateCareerPathEdgeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_node_id: uuid.UUID
    to_node_id: uuid.UUID
    edge_type: EdgeType = "promotion"
    min_months: int = Field(default=12, ge=0, le=240)
    required_skills: list[str] = Field(default_factory=list)
    required_evidence: list[str] = Field(default_factory=list)
    notes_vi: str | None = Field(default=None, max_length=1000)
    notes_en: str | None = Field(default=None, max_length=1000)
    reason: str = Field(..., min_length=5, max_length=500)


class CreateRegulatoryRuleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    occupation_id: uuid.UUID
    jurisdiction: str = Field(default="VN", min_length=2, max_length=16)
    license_name_vi: str = Field(..., min_length=3, max_length=200)
    license_name_en: str = Field(..., min_length=3, max_length=200)
    issuing_authority: str | None = Field(default=None, max_length=200)
    source_url: str | None = Field(default=None, max_length=500)
    reason: str = Field(..., min_length=5, max_length=500)


ReviewEntityType = Literal[
    "career_occupation",
    "career_path_version",
    "regulatory_rule",
    "salary_benchmark",
]


class SubmitCareerReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity_type: ReviewEntityType
    entity_id: uuid.UUID
    submit_notes: str = Field(..., min_length=5, max_length=1000)


class DecideCareerReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["approved", "rejected"]
    review_notes: str = Field(..., min_length=5, max_length=1000)


class CareerDataReviewItem(BaseModel):
    id: uuid.UUID
    entity_type: str
    entity_id: uuid.UUID
    submitter_id: uuid.UUID
    reviewer_id: uuid.UUID | None = None
    status: str
    checklist_json: dict[str, Any] = Field(default_factory=dict)
    submit_notes: str | None = None
    review_notes: str | None = None
    reviewed_at: datetime | None = None
    created_at: datetime


class CreateSalaryBenchmarkRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    occupation_id: uuid.UUID
    job_level_code: str = Field(..., min_length=2, max_length=64)
    jurisdiction: str = Field(default="VN", min_length=2, max_length=16)
    currency: str = Field(default="VND", min_length=3, max_length=8)
    p25_monthly: int = Field(..., ge=0)
    p50_monthly: int = Field(..., ge=0)
    p75_monthly: int = Field(..., ge=0)
    source_name: str = Field(..., min_length=3, max_length=200)
    source_url: str | None = Field(default=None, max_length=500)
    sample_year: int = Field(..., ge=2020, le=2035)
    reason: str = Field(..., min_length=5, max_length=500)


class SalaryBenchmarkItem(BaseModel):
    id: uuid.UUID
    occupation_id: uuid.UUID
    job_level_code: str
    jurisdiction: str
    currency: str
    p25_monthly: int
    p50_monthly: int
    p75_monthly: int
    source_name: str
    source_url: str | None = None
    sample_year: int
    verification_status: str
    created_at: datetime
