import uuid
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.modules.auth.schemas import UserClass
from app.modules.profile.taxonomy import derive_legacy_user_class, validate_taxonomy_codes


class SkillProficiency(StrEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


def _validate_optional_http_url(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if not (cleaned.startswith("https://") or cleaned.startswith("http://")):
        raise ValueError("URL must start with http:// or https://.")
    return cleaned


class ExperienceItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID | None = None
    company: str = Field(..., min_length=1, max_length=150)
    position: str = Field(..., min_length=1, max_length=150)
    start_date: date
    end_date: date | None = None
    is_current: bool = False
    description: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def validate_dates(self) -> "ExperienceItem":
        if self.is_current:
            self.end_date = None
        elif self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date must be greater than or equal to start_date.")
        return self


class EducationItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID | None = None
    institution: str = Field(..., min_length=1, max_length=200)
    degree: str = Field(..., min_length=1, max_length=120)
    field_of_study: str | None = Field(default=None, max_length=150)
    start_year: int | None = Field(default=None, ge=1950, le=2100)
    end_year: int | None = Field(default=None, ge=1950, le=2100)

    @model_validator(mode="after")
    def validate_years(self) -> "EducationItem":
        if (
            self.start_year is not None
            and self.end_year is not None
            and self.end_year < self.start_year
        ):
            raise ValueError("end_year must be greater than or equal to start_year.")
        return self


class SkillItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=100)
    proficiency: SkillProficiency = SkillProficiency.INTERMEDIATE
    years_of_experience: Decimal = Field(
        default=Decimal("0.0"),
        ge=Decimal("0.0"),
        le=Decimal("50.0"),
    )
    category: str | None = Field(default=None, max_length=64)

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Skill name cannot be blank.")
        return cleaned


class CertificationItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID | None = None
    name: str = Field(..., min_length=1, max_length=200)
    issuer: str = Field(..., min_length=1, max_length=150)
    issue_date: date | None = None
    expiry_date: date | None = None
    credential_url: str | None = Field(default=None, max_length=500)

    @field_validator("credential_url")
    @classmethod
    def check_url(cls, v: str | None) -> str | None:
        return _validate_optional_http_url(v)

    @model_validator(mode="after")
    def validate_dates(self) -> "CertificationItem":
        if (
            self.issue_date is not None
            and self.expiry_date is not None
            and self.expiry_date < self.issue_date
        ):
            raise ValueError("expiry_date must be greater than or equal to issue_date.")
        return self


class ProfileUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(..., min_length=2, max_length=150)
    title: str | None = Field(default=None, max_length=200)
    user_class: UserClass | None = None
    current_role: str | None = Field(default=None, max_length=120)
    target_role: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=120)
    bio: str | None = Field(default=None, max_length=3000)
    linkedin_url: str | None = Field(default=None, max_length=500)
    github_url: str | None = Field(default=None, max_length=500)
    industry_group_code: str | None = Field(default=None, max_length=64)
    industry_sector_code: str | None = Field(default=None, max_length=64)
    specialization_code: str | None = Field(default=None, max_length=64)
    career_goal_intent: str | None = Field(default=None, max_length=32)
    primary_occupation_id: uuid.UUID | None = None
    # Phase 12 Stage 1: Vietnam 2-tier Residence (01/07/2025) & Local Job Matching
    permanent_province_code: str | None = Field(default=None, max_length=16)
    permanent_ward_code: str | None = Field(default=None, max_length=24)
    permanent_street: str | None = Field(default=None, max_length=255)
    same_as_permanent_address: bool = False
    temporary_province_code: str | None = Field(default=None, max_length=16)
    temporary_ward_code: str | None = Field(default=None, max_length=24)
    temporary_street: str | None = Field(default=None, max_length=255)
    preferred_industrial_zone_code: str | None = Field(default=None, max_length=48)
    commute_radius_km: int = Field(default=15, ge=1, le=150)
    open_to_work: bool = False
    pdpl_recruitment_consent: bool = False
    experiences: list[ExperienceItem] = Field(default_factory=list, max_length=30)
    educations: list[EducationItem] = Field(default_factory=list, max_length=15)
    skills: list[SkillItem] = Field(default_factory=list, max_length=80)
    certifications: list[CertificationItem] = Field(default_factory=list, max_length=30)

    @field_validator("linkedin_url", "github_url")
    @classmethod
    def check_social_urls(cls, v: str | None) -> str | None:
        return _validate_optional_http_url(v)

    @field_validator("full_name")
    @classmethod
    def clean_full_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("full_name must be at least 2 characters.")
        return cleaned

    @model_validator(mode="after")
    def check_taxonomy_hierarchy(self) -> "ProfileUpdateRequest":
        group_code, sector_code, spec_code = validate_taxonomy_codes(
            self.industry_group_code,
            self.industry_sector_code,
            self.specialization_code,
        )
        self.industry_group_code = group_code
        self.industry_sector_code = sector_code
        self.specialization_code = spec_code
        if self.user_class is None:
            self.user_class = UserClass(
                derive_legacy_user_class(group_code, sector_code, spec_code)
            )
        return self


class ProfileResponse(BaseModel):
    full_name: str
    title: str | None = None
    user_class: UserClass
    current_role: str | None = None
    target_role: str | None = None
    location: str | None = None
    bio: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    avatar_url: str | None = None
    industry_group_code: str | None = None
    industry_sector_code: str | None = None
    specialization_code: str | None = None
    career_goal_intent: str | None = None
    primary_occupation_id: uuid.UUID | None = None
    permanent_province_code: str | None = None
    permanent_ward_code: str | None = None
    permanent_street: str | None = None
    same_as_permanent_address: bool = False
    temporary_province_code: str | None = None
    temporary_ward_code: str | None = None
    temporary_street: str | None = None
    preferred_industrial_zone_code: str | None = None
    commute_radius_km: int = 15
    open_to_work: bool = False
    open_to_work_locked: bool = False
    open_to_work_lock_company: str | None = None
    open_to_work_lock_start_date: date | None = None
    pdpl_recruitment_consent: bool = False
    pdpl_consent_at: datetime | None = None
    experiences: list[ExperienceItem] = Field(default_factory=list)
    educations: list[EducationItem] = Field(default_factory=list)
    skills: list[SkillItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)
    completeness_score: int
