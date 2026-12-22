import re
import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.i18n import OutputLanguage
from app.modules.profile.schemas import CertificationItem, EducationItem, ExperienceItem

_SLUG_REGEX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_DOMAIN_REGEX = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$"
)


class PortfolioTemplate(StrEnum):
    IT_PROFESSIONAL = "it_professional"
    DATA_ANALYST = "data_analyst"
    ENGINEER = "engineer"
    MANAGER = "manager"


class PortfolioHighlight(BaseModel):
    metric: str = Field(..., min_length=1, max_length=60)
    label: str = Field(..., min_length=2, max_length=120)


class PortfolioProject(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    role: str = Field(..., min_length=2, max_length=120)
    summary: str = Field(..., min_length=10, max_length=600)
    impact: str = Field(..., min_length=5, max_length=300)
    technologies: list[str] = Field(default_factory=list, max_length=15)


class LocalizedPortfolioExperience(BaseModel):
    position: str = Field(..., min_length=2, max_length=160)
    company: str = Field(..., min_length=1, max_length=180)
    start_date: str = Field(..., min_length=4, max_length=32)
    end_date: str | None = Field(default=None, max_length=32)
    is_current: bool = False
    description: str | None = Field(default=None, max_length=1500)


class LocalizedPortfolioEducation(BaseModel):
    degree: str = Field(..., min_length=2, max_length=160)
    field_of_study: str | None = Field(default=None, max_length=160)
    institution: str = Field(..., min_length=2, max_length=180)
    start_year: int | None = None
    end_year: int | None = None


class LocalizedPortfolioCertification(BaseModel):
    name: str = Field(..., min_length=2, max_length=180)
    issuer: str = Field(..., min_length=1, max_length=180)
    issue_date: str | None = Field(default=None, max_length=32)


class PortfolioContentLLMOutput(BaseModel):
    """Strict 100%-localized output schema generated via AI Gateway."""

    hero_title: str = Field(..., min_length=5, max_length=160)
    hero_subtitle: str = Field(..., min_length=10, max_length=300)
    localized_location: str | None = Field(default=None, max_length=160)
    about: str = Field(..., min_length=30, max_length=2000)
    core_skills: list[str] = Field(..., min_length=2, max_length=30)
    highlights: list[PortfolioHighlight] = Field(..., min_length=2, max_length=6)
    projects: list[PortfolioProject] = Field(..., min_length=2, max_length=8)
    experiences: list[LocalizedPortfolioExperience] = Field(default_factory=list, max_length=10)
    educations: list[LocalizedPortfolioEducation] = Field(default_factory=list, max_length=6)
    certifications: list[LocalizedPortfolioCertification] = Field(
        default_factory=list, max_length=10
    )
    call_to_action: str = Field(..., min_length=5, max_length=250)
    language: OutputLanguage = OutputLanguage.VI


class PortfolioGenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    template: PortfolioTemplate
    slug: str | None = Field(default=None, min_length=3, max_length=80)
    resume_id: uuid.UUID | None = None
    language: OutputLanguage = OutputLanguage.VI

    @field_validator("slug")
    @classmethod
    def check_slug(cls, v: str | None) -> str | None:
        if v is None:
            return None
        cleaned = v.strip().lower()
        if not _SLUG_REGEX.match(cleaned):
            raise ValueError(
                "Slug must contain only lowercase letters, numbers, and single hyphens."
            )
        return cleaned


class CustomDomainUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    custom_domain: str | None = Field(default=None, max_length=255)

    @field_validator("custom_domain")
    @classmethod
    def normalize_domain(cls, v: str | None) -> str | None:
        if v is None:
            return None
        cleaned = v.strip().lower()
        for prefix in ("https://", "http://"):
            if cleaned.startswith(prefix):
                cleaned = cleaned[len(prefix) :]
        cleaned = cleaned.split("/", 1)[0].strip().rstrip(".")
        if not cleaned:
            return None
        if not _DOMAIN_REGEX.match(cleaned):
            raise ValueError("Invalid domain format. Example: portfolio.yourdomain.com")
        return cleaned


class PortfolioResponse(BaseModel):
    portfolio_id: uuid.UUID
    language: OutputLanguage = OutputLanguage.VI
    template: PortfolioTemplate
    slug: str
    portfolio_url: str
    pdf_url: str | None = None
    qr_url: str | None = None
    custom_domain: str | None = None
    view_count: int = 0
    qr_scan_count: int = 0
    last_viewed_at: datetime | None = None
    content: PortfolioContentLLMOutput
    is_published: bool
    model_used: str
    created_at: datetime
    updated_at: datetime


class PublicPortfolioResponse(BaseModel):
    full_name: str
    title: str | None = None
    location: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    avatar_url: str | None = None
    industry_group_code: str | None = None
    industry_sector_code: str | None = None
    specialization_code: str | None = None
    language: OutputLanguage = OutputLanguage.VI
    alternate_slugs: dict[str, str] = Field(default_factory=dict)
    template: PortfolioTemplate
    slug: str
    portfolio_url: str
    custom_domain: str | None = None
    pdf_url: str | None = None
    qr_url: str | None = None
    content: PortfolioContentLLMOutput
    experiences: list[ExperienceItem] = Field(default_factory=list)
    educations: list[EducationItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)
