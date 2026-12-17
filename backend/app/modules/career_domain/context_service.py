import re
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import User
from app.modules.career.models import CareerRoadmap, SkillGap
from app.modules.career_domain.models import (
    CareerOccupation,
    CareerPathEdge,
    CareerPathNode,
    CareerPathVersion,
    CareerUserPosition,
    JobLevel,
    RegulatoryRule,
    SalaryBenchmark,
)
from app.modules.portfolio.models import Portfolio
from app.modules.profile.models import Certification, Skill, UserProfile, UserSkill

REGION_PATTERNS: list[tuple[str, str]] = [
    (r"hồ chí minh|ho chi minh|hcm|tp\.?\s*hcm|sài gòn|saigon", "TP. Hồ Chí Minh"),
    (r"hà nội|ha noi|hanoi", "Hà Nội"),
    (r"đà nẵng|da nang|danang", "Đà Nẵng"),
    (r"bình dương|binh duong", "Bình Dương"),
    (r"đồng nai|dong nai", "Đồng Nai"),
    (r"bắc ninh|bac ninh", "Bắc Ninh"),
    (r"hải phòng|hai phong", "Hải Phòng"),
    (r"cần thơ|can tho", "Cần Thơ"),
    (r"singapore", "Singapore"),
    (r"remote|từ xa", "Remote / Toàn quốc"),
]


def normalize_market_region(raw_location: str | None) -> str:
    """Extract clean city/region(s) from a full company/street address."""
    if not raw_location or not raw_location.strip():
        return "TP. Hồ Chí Minh"
    lowered = raw_location.lower()
    matched: list[str] = []
    for pattern, canonical in REGION_PATTERNS:
        if re.search(pattern, lowered) and canonical not in matched:
            matched.append(canonical)
    if matched:
        return " / ".join(matched[:2])
    # Fallback: take last comma-separated segment if short
    parts = [p.strip() for p in raw_location.split(",") if p.strip()]
    if parts:
        candidate = parts[-1]
        if len(candidate) <= 40:
            return candidate
    return "Việt Nam"


def infer_career_levels(
    *,
    job_level_code: str | None,
    target_role: str | None,
    current_role: str | None,
) -> tuple[str, str, str]:
    """Return (canonical_level_code, interview_level, salary_level) from position or role titles."""
    if job_level_code:
        code = job_level_code.lower()
        if code in ("director", "executive", "vp", "c_level"):
            return ("director", "manager", "Director")
        if code in ("manager", "lead", "supervisor"):
            return ("manager", "manager", "Manager")
        if code in ("senior", "principal", "specialist"):
            return ("senior", "senior", "Senior")
        if code in ("junior", "entry", "intern", "unskilled"):
            return ("junior", "junior", "Junior")
        return ("mid", "mid", "Mid-Level")

    probe = f"{target_role or ''} {current_role or ''}".lower()
    if any(k in probe for k in ("giám đốc", "director", "cto", "cio", "ceo", "cfo", "vp ", "head")):
        return ("director", "manager", "Director")
    if any(k in probe for k in ("trưởng phòng", "quản lý", "manager", "trưởng nhóm", "lead")):
        return ("manager", "manager", "Manager")
    if any(k in probe for k in ("senior", "chuyên gia", "principal", "cao cấp", "architect")):
        return ("senior", "senior", "Senior")
    if any(k in probe for k in ("junior", "fresher", "thực tập", "intern", "sinh viên", "mới")):
        return ("junior", "junior", "Junior")
    return ("mid", "mid", "Mid-Level")


def resolve_learning_partners(industry_group_code: str | None) -> list[str]:
    """Return industry-appropriate learning partners instead of IT-only hardcoded list."""
    code = (industry_group_code or "").lower()
    if code in ("tech-data", "engineering-manufacturing"):
        return [
            "Microsoft Learn",
            "AWS Skill Builder",
            "Coursera",
            "Udemy",
            "Google Career Certificates",
            "Pluralsight",
        ]
    if code in ("finance-accounting", "business-management"):
        return [
            "Coursera Business",
            "LinkedIn Learning",
            "ACCA / CFA Institute",
            "Harvard Online",
            "Udemy Business",
        ]
    if code in ("healthcare-life-sciences",):
        return [
            "Coursera Health",
            "CME / Bộ Y tế",
            "WHO OpenWHO",
            "Johns Hopkins Online",
            "edX Healthcare",
        ]
    if code in ("education-training", "law-legal-public"):
        return [
            "Coursera",
            "edX",
            "LinkedIn Learning",
            "FutureLearn",
            "Google Workspace Academy",
        ]
    if code in ("marketing-sales-media", "design-creative"):
        return [
            "HubSpot Academy",
            "Google Digital Garage",
            "Coursera",
            "Domestika / IxDF",
            "LinkedIn Learning",
        ]
    return [
        "Coursera",
        "LinkedIn Learning",
        "Udemy",
        "Google Career Certificates",
        "edX",
    ]


class CareerPathSuggestionItem(BaseModel):
    from_label: str
    to_label: str
    edge_type: str = "promotion"
    min_months: int = 12


class RegulatoryRuleSummary(BaseModel):
    rule_code: str
    title_vi: str
    title_en: str
    authority: str
    is_mandatory: bool
    verification_status: str


class SalaryBenchmarkSummary(BaseModel):
    role_title: str
    level: str
    location: str
    p25_vnd: int
    p50_vnd: int
    p75_vnd: int
    source_name: str | None = None
    verification_status: str = "unverified"


class SkillGapSummary(BaseModel):
    skill_name: str
    priority: str
    current_level: str | None = None
    target_level: str | None = None


class UserCareerContextResponse(BaseModel):
    # Profile & Taxonomy L1-L3
    full_name: str
    industry_group_code: str | None = None
    industry_sector_code: str | None = None
    specialization_code: str | None = None
    current_role: str | None = None
    target_role: str | None = None
    career_goal_intent: str | None = None
    raw_location: str | None = None
    normalized_market_region: str

    # Occupation L4 & Level
    occupation_id: str | None = None
    occupation_code: str | None = None
    occupation_name_vi: str | None = None
    occupation_name_en: str | None = None
    occupation_is_regulated: bool = False
    occupation_explicitly_set: bool = False
    job_level_id: str | None = None
    job_level_code: str
    job_level_name_vi: str
    job_level_name_en: str
    inferred_interview_level: str
    inferred_salary_level: str

    # Industry-adaptive UX hints
    is_tech_industry: bool
    show_github_field: bool
    interview_technical_label_vi: str
    interview_technical_label_en: str
    learning_partners: list[str] = Field(default_factory=list)
    rubric_config: dict[str, Any] = Field(default_factory=dict)

    # Live domain intelligence
    career_path_suggestions: list[CareerPathSuggestionItem] = Field(default_factory=list)
    regulatory_rules: list[RegulatoryRuleSummary] = Field(default_factory=list)
    salary_benchmarks: list[SalaryBenchmarkSummary] = Field(default_factory=list)
    skill_gaps: list[SkillGapSummary] = Field(default_factory=list)
    existing_skills: list[str] = Field(default_factory=list)
    existing_certifications: list[str] = Field(default_factory=list)

    # Cross-module drift detection
    roadmap_current_role: str | None = None
    roadmap_target_role: str | None = None
    roadmap_out_of_sync: bool = False
    portfolio_hero_title: str | None = None
    portfolio_out_of_sync: bool = False


LEVEL_LABELS: dict[str, tuple[str, str]] = {
    "junior": ("Mới bắt đầu / Junior", "Entry / Junior"),
    "mid": ("Trung cấp (Mid-Level)", "Mid-Level"),
    "senior": ("Chuyên gia / Senior", "Senior / Specialist"),
    "manager": ("Quản lý / Trưởng phòng", "Manager / Lead"),
    "director": ("Giám đốc / Lãnh đạo cấp cao", "Director / Executive"),
}


class CareerContextService:
    """Single Source of Truth for a user's live cross-module career context."""

    @staticmethod
    async def get_user_career_context(
        db: AsyncSession,
        user: User,
    ) -> UserCareerContextResponse:
        profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
        position = await db.scalar(
            select(CareerUserPosition)
            .where(
                CareerUserPosition.user_id == user.id,
                CareerUserPosition.is_current.is_(True),
            )
            .order_by(desc(CareerUserPosition.created_at))
            .limit(1)
        )

        # Resolve Occupation L4 (explicit from profile or position)
        occ_id = (profile.primary_occupation_id if profile else None) or (
            position.occupation_id if position else None
        )
        occupation: CareerOccupation | None = None
        if occ_id is not None:
            occupation = await db.scalar(
                select(CareerOccupation).where(CareerOccupation.id == occ_id)
            )
        explicit_occ = occupation is not None

        # Resolve JobLevel (explicit from position or inferred from role titles)
        explicit_level: JobLevel | None = None
        if position and position.job_level_id:
            explicit_level = await db.scalar(
                select(JobLevel).where(JobLevel.id == position.job_level_id)
            )

        current_role = (profile.current_role if profile else None) or (
            position.custom_title if position else None
        )
        target_role = profile.target_role if profile else None
        raw_location = profile.location if profile else None
        industry_group = profile.industry_group_code if profile else None

        canonical_lvl, interview_lvl, salary_lvl = infer_career_levels(
            job_level_code=explicit_level.code if explicit_level else None,
            target_role=target_role,
            current_role=current_role,
        )
        lvl_vi, lvl_en = (
            (explicit_level.name_vi, explicit_level.name_en)
            if explicit_level
            else LEVEL_LABELS.get(canonical_lvl, LEVEL_LABELS["mid"])
        )

        is_tech = (industry_group or "").lower() in ("tech-data", "")
        if occupation and isinstance(occupation.profile_config_json, dict):
            show_github = bool(occupation.profile_config_json.get("show_github", is_tech))
        else:
            show_github = is_tech

        # Load Career Paths for Occupation L4
        path_suggestions: list[CareerPathSuggestionItem] = []
        reg_rules: list[RegulatoryRuleSummary] = []
        if occupation is not None:
            latest_ver = await db.scalar(
                select(CareerPathVersion)
                .where(CareerPathVersion.occupation_id == occupation.id)
                .order_by(desc(CareerPathVersion.version))
                .limit(1)
            )
            if latest_ver is not None:
                nodes = (
                    await db.scalars(
                        select(CareerPathNode).where(
                            CareerPathNode.path_version_id == latest_ver.id
                        )
                    )
                ).all()
                edges = (
                    await db.scalars(
                        select(CareerPathEdge).where(
                            CareerPathEdge.path_version_id == latest_ver.id
                        )
                    )
                ).all()
                node_map = {n.id: n for n in nodes}
                for e in edges[:6]:
                    src = node_map.get(e.from_node_id)
                    dst = node_map.get(e.to_node_id)
                    if src and dst:
                        path_suggestions.append(
                            CareerPathSuggestionItem(
                                from_label=src.label_vi,
                                to_label=dst.label_vi,
                                edge_type=e.edge_type,
                                min_months=e.min_months,
                            )
                        )

            rule_rows = (
                await db.scalars(
                    select(RegulatoryRule).where(RegulatoryRule.occupation_id == occupation.id)
                )
            ).all()
            reg_rules = [
                RegulatoryRuleSummary(
                    rule_code=r.rule_code,
                    title_vi=r.title_vi,
                    title_en=r.title_en,
                    authority=r.authority,
                    is_mandatory=r.is_mandatory,
                    verification_status=r.verification_status,
                )
                for r in rule_rows
            ]

        # If no L4 path edges yet, build contextual suggestion from user's own current->target
        if not path_suggestions and current_role and target_role:
            path_suggestions.append(
                CareerPathSuggestionItem(
                    from_label=current_role,
                    to_label=target_role,
                    edge_type="promotion",
                    min_months=12,
                )
            )

        # Sourced Salary Benchmarks matching occupation
        if occupation is not None:
            occ_benches = (
                await db.scalars(
                    select(SalaryBenchmark)
                    .where(SalaryBenchmark.occupation_id == occupation.id)
                    .order_by(desc(SalaryBenchmark.sample_year))
                    .limit(4)
                )
            ).all()
        else:
            occ_benches = (
                await db.scalars(
                    select(SalaryBenchmark)
                    .order_by(desc(SalaryBenchmark.sample_year))
                    .limit(4)
                )
            ).all()

        fallback_role = target_role or current_role or "Chuyên viên"
        salary_benchmarks = [
            SalaryBenchmarkSummary(
                role_title=occupation.name_vi if occupation else fallback_role,
                level=b.job_level_code,
                location=b.jurisdiction,
                p25_vnd=b.p25_monthly,
                p50_vnd=b.p50_monthly,
                p75_vnd=b.p75_monthly,
                source_name=f"{b.source_name} ({b.sample_year})",
                verification_status=b.verification_status,
            )
            for b in occ_benches
        ]

        # Latest Roadmap + Skill Gaps + Drift detection
        latest_roadmap = await db.scalar(
            select(CareerRoadmap)
            .where(CareerRoadmap.user_id == user.id)
            .order_by(desc(CareerRoadmap.created_at))
            .limit(1)
        )
        skill_gaps: list[SkillGapSummary] = []
        roadmap_out_of_sync = False
        latest_gap = await db.scalar(
            select(SkillGap)
            .where(SkillGap.user_id == user.id)
            .order_by(desc(SkillGap.created_at))
            .limit(1)
        )
        if latest_gap is not None and isinstance(latest_gap.missing_skills, list):
            for item in latest_gap.missing_skills[:12]:
                if isinstance(item, dict):
                    s_name = str(item.get("skill") or item.get("name") or "").strip()
                    if s_name:
                        skill_gaps.append(
                            SkillGapSummary(
                                skill_name=s_name,
                                priority=str(item.get("priority") or "high"),
                                current_level=item.get("current_level"),
                                target_level=item.get("target_level"),
                            )
                        )
                elif isinstance(item, str) and item.strip():
                    skill_gaps.append(
                        SkillGapSummary(skill_name=item.strip(), priority="high")
                    )

        if latest_roadmap is not None and (
            (
                current_role
                and latest_roadmap.current_role
                and current_role.strip().lower() != latest_roadmap.current_role.strip().lower()
            )
            or (
                target_role
                and latest_roadmap.target_role
                and target_role.strip().lower() != latest_roadmap.target_role.strip().lower()
            )
        ):
            roadmap_out_of_sync = True

        # Existing skills & certifications from Profile
        skill_names = (
            await db.scalars(
                select(Skill.name)
                .join(UserSkill, UserSkill.skill_id == Skill.id)
                .where(UserSkill.user_id == user.id)
                .order_by(Skill.name.asc())
            )
        ).all()
        cert_names = (
            await db.scalars(
                select(Certification.name)
                .where(Certification.user_id == user.id)
                .order_by(Certification.name.asc())
            )
        ).all()

        # Latest Portfolio + Drift detection
        latest_portfolio = await db.scalar(
            select(Portfolio)
            .where(Portfolio.user_id == user.id, Portfolio.deleted_at.is_(None))
            .order_by(desc(Portfolio.updated_at))
            .limit(1)
        )
        portfolio_hero: str | None = None
        portfolio_out_of_sync = False
        if latest_portfolio is not None and isinstance(latest_portfolio.content, dict):
            raw_hero = latest_portfolio.content.get("hero_title")
            portfolio_hero = str(raw_hero) if raw_hero else None
            if (
                portfolio_hero
                and current_role
                and current_role.strip().lower() not in portfolio_hero.lower()
                and (not target_role or target_role.strip().lower() not in portfolio_hero.lower())
            ):
                portfolio_out_of_sync = True

        return UserCareerContextResponse(
            full_name=user.full_name,
            industry_group_code=industry_group,
            industry_sector_code=profile.industry_sector_code if profile else None,
            specialization_code=profile.specialization_code if profile else None,
            current_role=current_role,
            target_role=target_role,
            career_goal_intent=profile.career_goal_intent if profile else None,
            raw_location=raw_location,
            normalized_market_region=normalize_market_region(raw_location),
            occupation_id=str(occupation.id) if occupation else None,
            occupation_code=occupation.code if occupation else None,
            occupation_name_vi=occupation.name_vi if occupation else None,
            occupation_name_en=occupation.name_en if occupation else None,
            occupation_is_regulated=bool(occupation.is_regulated) if occupation else False,
            occupation_explicitly_set=explicit_occ,
            job_level_id=str(explicit_level.id) if explicit_level else None,
            job_level_code=canonical_lvl,
            job_level_name_vi=lvl_vi,
            job_level_name_en=lvl_en,
            inferred_interview_level=interview_lvl,
            inferred_salary_level=salary_lvl,
            is_tech_industry=is_tech,
            show_github_field=show_github,
            interview_technical_label_vi=(
                "Vòng Chuyên môn (Technical)"
                if is_tech
                else "Vòng Nghiệp vụ & Tình huống chuyên ngành"
            ),
            interview_technical_label_en=(
                "Technical Interview" if is_tech else "Domain & Case Interview"
            ),
            learning_partners=resolve_learning_partners(industry_group),
            rubric_config=dict(occupation.rubric_config_json or {}) if occupation else {},
            career_path_suggestions=path_suggestions,
            regulatory_rules=reg_rules,
            salary_benchmarks=salary_benchmarks,
            skill_gaps=skill_gaps,
            existing_skills=list(skill_names),
            existing_certifications=list(cert_names),
            roadmap_current_role=latest_roadmap.current_role if latest_roadmap else None,
            roadmap_target_role=latest_roadmap.target_role if latest_roadmap else None,
            roadmap_out_of_sync=roadmap_out_of_sync,
            portfolio_hero_title=portfolio_hero,
            portfolio_out_of_sync=portfolio_out_of_sync,
        )
