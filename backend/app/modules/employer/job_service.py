"""Phase 12 Stage 4: Employer Job Postings & Deterministic Job-to-Candidate Matching Engine."""

import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.employer.billing_service import EmployerBillingService
from app.modules.employer.models import EmployerAccount, EmployerJobPosting
from app.modules.employer.service import EmployerService, mask_candidate_name
from app.modules.location.service import LocationService, haversine_km
from app.modules.profile.models import UserProfile
from app.modules.worker_dossier.models import WorkerDossier
from app.modules.worker_dossier.service import (
    LICENSE_OPTIONS,
    PRACTICAL_SKILL_OPTIONS,
    SHIFT_OPTIONS,
    WORKER_TIER_OPTIONS,
)

STATUTORY_BENEFITS: list[dict[str, str]] = [
    {
        "code": "bhxh_bhyt_bhtn",
        "label_vi": "Đóng đầy đủ BHXH, BHYT, BHTN theo luật (Điều 168 BLLĐ)",
    },
    {
        "code": "phep_nam_12_ngay",
        "label_vi": "Nghỉ phép năm tối thiểu 12 ngày hưởng nguyên lương (Điều 113)",
    },
    {
        "code": "nghi_le_tet",
        "label_vi": "Nghỉ Lễ, Tết hưởng nguyên lương theo quy định (Điều 112)",
    },
    {
        "code": "phu_cap_lam_dem_tang_ca",
        "label_vi": "Lương tăng ca (≥150%/200%/300%) & phụ cấp ca đêm ≥30% (Điều 98)",
    },
    {
        "code": "bao_ho_atld",
        "label_vi": "Trang bị bảo hộ lao động & khám sức khỏe định kỳ (Luật ATVSLĐ)",
    },
]

EXTRA_BENEFITS: list[dict[str, str]] = [
    {"code": "thuong_thang_13", "label_vi": "Thưởng lương tháng 13 / Thưởng Tết"},
    {"code": "bao_an_ca", "label_vi": "Bao cơm / Phụ cấp cơm ca miễn phí"},
    {"code": "xe_dua_don", "label_vi": "Xe đưa đón công nhân theo tuyến"},
    {"code": "phu_cap_nha_tro_xang_xe", "label_vi": "Phụ cấp nhà trọ / xăng xe / chuyên cần"},
    {"code": "bao_hiem_tai_nan_247", "label_vi": "Bảo hiểm tai nạn 24/7 / Sức khỏe tư nhân"},
    {"code": "ky_tuc_xa", "label_vi": "Hỗ trợ ký túc xá / nhà lưu trú công nhân"},
    {"code": "dao_tao_nang_bac", "label_vi": "Đào tạo nghề miễn phí & xét nâng bậc định kỳ"},
]

POSITION_LEVEL_OPTIONS: list[str] = [
    "Công nhân / Lao động trực tiếp",
    "Nhân viên / Kỹ thuật viên",
    "Tổ trưởng / Giám sát ca",
    "Chuyên viên / Kỹ sư",
    "Trưởng phòng / Quản lý sản xuất",
]


class UpsertJobPostingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(..., min_length=4, max_length=180)
    worker_tier: str = Field(
        default="unskilled_general",
        pattern=r"^(unskilled_general|skilled_trade|multi_skilled|formal_professional)$",
    )
    position_level: str = Field(
        default="Công nhân / Lao động trực tiếp", min_length=2, max_length=64
    )
    job_description: str = Field(..., min_length=10, max_length=4000)
    requirements_text: str | None = Field(default=None, max_length=2000)
    work_schedule_types: list[str] = Field(default_factory=list, max_length=10)
    statutory_benefits: list[str] = Field(default_factory=list, max_length=10)
    extra_benefits: list[str] = Field(default_factory=list, max_length=15)
    salary_min_vnd: int | None = Field(default=None, ge=0, le=500_000_000)
    salary_max_vnd: int | None = Field(default=None, ge=0, le=500_000_000)
    salary_negotiable: bool = False
    headcount: int = Field(default=1, ge=1, le=5000)
    required_skills: list[str] = Field(default_factory=list, max_length=25)
    required_licenses: list[str] = Field(default_factory=list, max_length=15)
    min_years_exp: int = Field(default=0, ge=0, le=30)
    max_distance_km: int = Field(default=25, ge=0, le=200)
    province_code: str = Field(..., min_length=2, max_length=16)
    ward_code: str | None = Field(default=None, max_length=24)
    industrial_zone_code: str | None = Field(default=None, max_length=48)
    work_address_detail: str | None = Field(default=None, max_length=255)
    status: str = Field(default="open", pattern=r"^(open|paused|closed)$")


def score_candidate_against_job(
    *,
    job: EmployerJobPosting,
    candidate_tier: str,
    candidate_shifts: list[str],
    candidate_skills: list[str],
    candidate_licenses: list[str],
    candidate_years_exp: int,
    candidate_expected_salary: int | None,
    candidate_availability: str,
    distance_km: float | None,
    same_province: bool,
    strict_tier: bool = True,
    strict_licenses: bool = False,
) -> dict[str, Any] | None:
    """Deterministic, zero-hallucination job-to-candidate filter and 0-100% match scorer."""
    # Hard Filter 1: Worker Tier must match when strict_tier=True
    if strict_tier and candidate_tier != job.worker_tier:
        return None

    # Hard Filter 2: Minimum experience
    if candidate_years_exp < int(job.min_years_exp or 0):
        return None

    # Hard Filter 3: Distance / Province boundary
    max_km = int(job.max_distance_km or 0)
    if max_km > 0:
        if distance_km is not None and distance_km > max_km:
            return None
        if distance_km is None and job.province_code and not same_province:
            return None

    # Hard Filter 4: Mandatory licenses if strict_licenses=True
    req_licenses = list(job.required_licenses or [])
    missing_licenses = [lic for lic in req_licenses if lic not in candidate_licenses]
    if strict_licenses and missing_licenses:
        return None

    score = 0
    matched_reasons: list[str] = []
    missing_criteria: list[str] = []

    # 1. Location & Distance (max 30 pts)
    if distance_km is not None:
        if distance_km <= 5:
            score += 30
            matched_reasons.append(f"Rất gần nơi làm việc (~{distance_km} km)")
        elif distance_km <= 15:
            score += 24
            matched_reasons.append(f"Trong khu vực lân cận (~{distance_km} km)")
        else:
            score += 18
            matched_reasons.append(f"Trong bán kính cho phép (~{distance_km} km)")
    elif same_province:
        score += 20
        matched_reasons.append("Cùng Tỉnh/Thành phố")

    # 2. Worker Tier & Shift Schedule (max 25 pts)
    if candidate_tier == job.worker_tier:
        score += 15
        matched_reasons.append("Đúng nhóm lao động yêu cầu")
    else:
        score += 6
        missing_criteria.append("Khác nhóm lao động mục tiêu")

    req_shifts = list(job.work_schedule_types or [])
    overlap_shifts = [s for s in req_shifts if s in candidate_shifts]
    if not req_shifts or overlap_shifts:
        score += 10
        if overlap_shifts:
            matched_reasons.append("Đáp ứng ca làm việc yêu cầu")
    else:
        missing_criteria.append("Chưa trùng lịch làm ca")

    # 3. Practical Skills & Licenses (max 25 pts)
    req_skills = list(job.required_skills or [])
    if req_skills:
        hit_skills = [sk for sk in req_skills if sk in candidate_skills]
        ratio = len(hit_skills) / len(req_skills)
        score += round(15 * ratio)
        if hit_skills:
            matched_reasons.append(f"Khớp {len(hit_skills)}/{len(req_skills)} kỹ năng thực hành")
        if len(hit_skills) < len(req_skills):
            missing_criteria.append(f"Thiếu {len(req_skills) - len(hit_skills)} kỹ năng yêu cầu")
    else:
        score += 15

    if req_licenses:
        hit_lic = len(req_licenses) - len(missing_licenses)
        score += round(10 * (hit_lic / len(req_licenses)))
        if not missing_licenses:
            matched_reasons.append("Đủ bằng lái / chứng chỉ bắt buộc")
        else:
            missing_criteria.append(f"Thiếu chứng chỉ: {', '.join(missing_licenses)}")
    else:
        score += 10

    # 4. Salary Expectation & Availability (max 20 pts)
    if (
        job.salary_negotiable
        or candidate_expected_salary is None
        or job.salary_max_vnd is None
        or candidate_expected_salary <= job.salary_max_vnd
    ):
        score += 12
        matched_reasons.append("Mức lương kỳ vọng phù hợp ngân sách")
    else:
        missing_criteria.append("Lương kỳ vọng cao hơn mức tối đa tin tuyển")

    if candidate_availability == "immediate":
        score += 8
        matched_reasons.append("Có thể đi làm ngay")
    elif candidate_availability == "within_7_days":
        score += 5
        matched_reasons.append("Nhận việc trong 7 ngày")
    else:
        score += 3

    return {
        "match_score": min(100, score),
        "match_reasons": matched_reasons,
        "missing_criteria": missing_criteria,
    }


def _format_salary_text(job: EmployerJobPosting) -> str:
    if job.salary_negotiable or (not job.salary_min_vnd and not job.salary_max_vnd):
        return "Thỏa thuận theo tay nghề"
    if job.salary_min_vnd and job.salary_max_vnd:
        lo = round(job.salary_min_vnd / 1_000_000, 1)
        hi = round(job.salary_max_vnd / 1_000_000, 1)
        return f"{lo:g} - {hi:g} triệu VNĐ/tháng"
    val = round((job.salary_min_vnd or job.salary_max_vnd or 0) / 1_000_000, 1)
    return f"Từ {val:g} triệu VNĐ/tháng"


class EmployerJobService:
    @staticmethod
    def get_catalog() -> dict[str, Any]:
        return {
            "worker_tiers": WORKER_TIER_OPTIONS,
            "position_levels": POSITION_LEVEL_OPTIONS,
            "work_schedules": SHIFT_OPTIONS,
            "statutory_benefits": STATUTORY_BENEFITS,
            "extra_benefits": EXTRA_BENEFITS,
            "skills": PRACTICAL_SKILL_OPTIONS,
            "licenses": LICENSE_OPTIONS,
        }

    @staticmethod
    async def _serialize_job(db: AsyncSession, job: EmployerJobPosting) -> dict[str, Any]:
        loc_sum = await LocationService.format_address_summary(
            db,
            province_code=job.province_code,
            ward_code=job.ward_code,
            industrial_zone_code=job.industrial_zone_code,
        )
        return {
            "id": str(job.id),
            "employer_id": str(job.employer_id),
            "title": job.title,
            "worker_tier": job.worker_tier,
            "position_level": job.position_level,
            "job_description": job.job_description,
            "requirements_text": job.requirements_text,
            "work_schedule_types": list(job.work_schedule_types or []),
            "statutory_benefits": list(job.statutory_benefits or []),
            "extra_benefits": list(job.extra_benefits or []),
            "salary_min_vnd": job.salary_min_vnd,
            "salary_max_vnd": job.salary_max_vnd,
            "salary_negotiable": bool(job.salary_negotiable),
            "salary_display": _format_salary_text(job),
            "headcount": int(job.headcount or 1),
            "required_skills": list(job.required_skills or []),
            "required_licenses": list(job.required_licenses or []),
            "min_years_exp": int(job.min_years_exp or 0),
            "max_distance_km": int(job.max_distance_km or 25),
            "province_code": job.province_code,
            "ward_code": job.ward_code,
            "industrial_zone_code": job.industrial_zone_code,
            "work_address_detail": job.work_address_detail,
            "location_summary": loc_sum,
            "status": job.status,
            "created_at": job.created_at.isoformat(),
        }

    @classmethod
    async def list_employer_jobs(
        cls,
        db: AsyncSession,
        user: User,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any]:
        emp = employer or await db.scalar(
            select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
        )
        items: list[dict[str, Any]] = []
        if emp is not None:
            rows = list(
                (
                    await db.scalars(
                        select(EmployerJobPosting)
                        .where(EmployerJobPosting.employer_id == emp.id)
                        .order_by(EmployerJobPosting.created_at.desc())
                    )
                ).all()
            )
            for j in rows:
                items.append(await cls._serialize_job(db, j))
        return {"jobs": items, "catalog": cls.get_catalog()}

    @classmethod
    async def create_job(
        cls,
        db: AsyncSession,
        user: User,
        payload: UpsertJobPostingRequest,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any]:
        emp = await EmployerService._require_verified_employer(db, user, employer=employer)
        await EmployerBillingService.require_and_consume_job_credit(db, emp.id)
        if (
            payload.salary_min_vnd is not None
            and payload.salary_max_vnd is not None
            and payload.salary_max_vnd < payload.salary_min_vnd
        ):
            raise AppException(
                code="INVALID_SALARY_RANGE",
                message="Mức lương tối đa phải lớn hơn hoặc bằng mức lương tối thiểu.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        now = datetime.now(UTC)
        job = EmployerJobPosting(
            id=uuid.uuid4(),
            employer_id=emp.id,
            title=payload.title.strip(),
            worker_tier=payload.worker_tier,
            position_level=payload.position_level.strip(),
            job_description=payload.job_description.strip(),
            requirements_text=(payload.requirements_text or "").strip() or None,
            work_schedule_types=list(dict.fromkeys(payload.work_schedule_types)),
            statutory_benefits=list(dict.fromkeys(payload.statutory_benefits)),
            extra_benefits=list(dict.fromkeys(payload.extra_benefits)),
            salary_min_vnd=payload.salary_min_vnd,
            salary_max_vnd=payload.salary_max_vnd,
            salary_negotiable=payload.salary_negotiable,
            headcount=payload.headcount,
            required_skills=list(dict.fromkeys(payload.required_skills)),
            required_licenses=list(dict.fromkeys(payload.required_licenses)),
            min_years_exp=payload.min_years_exp,
            max_distance_km=payload.max_distance_km,
            province_code=payload.province_code,
            ward_code=payload.ward_code or None,
            industrial_zone_code=payload.industrial_zone_code or None,
            work_address_detail=(payload.work_address_detail or "").strip() or None,
            status=payload.status,
            created_at=now,
            updated_at=now,
        )
        db.add(job)
        await AuditService.log_event(
            db,
            action="employer.job_posting.created",
            resource_type="employer_job_posting",
            user_id=user.id,
            resource_id=job.id,
            metadata={"title": job.title, "worker_tier": job.worker_tier},
        )
        await db.commit()
        return await cls._serialize_job(db, job)

    @classmethod
    async def update_job(
        cls,
        db: AsyncSession,
        user: User,
        job_id: uuid.UUID,
        payload: UpsertJobPostingRequest,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any]:
        emp = await EmployerService._require_verified_employer(db, user, employer=employer)
        await EmployerBillingService.require_active_candidate_access(db, emp.id, consume_one=False)
        await EmployerBillingService.require_active_candidate_access(db, emp.id, consume_one=False)
        job = await db.scalar(
            select(EmployerJobPosting).where(
                EmployerJobPosting.id == job_id,
                EmployerJobPosting.employer_id == emp.id,
            )
        )
        if job is None:
            raise AppException(
                code="JOB_POSTING_NOT_FOUND",
                message="Không tìm thấy tin tuyển dụng.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        job.title = payload.title.strip()
        job.worker_tier = payload.worker_tier
        job.position_level = payload.position_level.strip()
        job.job_description = payload.job_description.strip()
        job.requirements_text = (payload.requirements_text or "").strip() or None
        job.work_schedule_types = list(dict.fromkeys(payload.work_schedule_types))
        job.statutory_benefits = list(dict.fromkeys(payload.statutory_benefits))
        job.extra_benefits = list(dict.fromkeys(payload.extra_benefits))
        job.salary_min_vnd = payload.salary_min_vnd
        job.salary_max_vnd = payload.salary_max_vnd
        job.salary_negotiable = payload.salary_negotiable
        job.headcount = payload.headcount
        job.required_skills = list(dict.fromkeys(payload.required_skills))
        job.required_licenses = list(dict.fromkeys(payload.required_licenses))
        job.min_years_exp = payload.min_years_exp
        job.max_distance_km = payload.max_distance_km
        job.province_code = payload.province_code
        job.ward_code = payload.ward_code or None
        job.industrial_zone_code = payload.industrial_zone_code or None
        job.work_address_detail = (payload.work_address_detail or "").strip() or None
        job.status = payload.status
        job.updated_at = datetime.now(UTC)
        await db.commit()
        return await cls._serialize_job(db, job)

    @classmethod
    async def match_candidates_for_job(
        cls,
        db: AsyncSession,
        user: User,
        job_id: uuid.UUID,
        *,
        employer: EmployerAccount | None = None,
        strict_tier: bool = True,
        strict_licenses: bool = False,
    ) -> dict[str, Any]:
        emp = await EmployerService._require_verified_employer(db, user, employer=employer)
        await EmployerBillingService.require_active_candidate_access(db, emp.id, consume_one=False)
        await EmployerBillingService.require_active_candidate_access(db, emp.id, consume_one=False)
        job = await db.scalar(
            select(EmployerJobPosting).where(
                EmployerJobPosting.id == job_id,
                EmployerJobPosting.employer_id == emp.id,
            )
        )
        if job is None:
            raise AppException(
                code="JOB_POSTING_NOT_FOUND",
                message="Không tìm thấy tin tuyển dụng.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        job_lat, job_lng = await EmployerService._resolve_coords(
            db,
            province_code=job.province_code,
            ward_code=job.ward_code,
            kcn_code=job.industrial_zone_code,
        )

        rows = (
            await db.execute(
                select(User, UserProfile, WorkerDossier)
                .join(UserProfile, UserProfile.user_id == User.id)
                .outerjoin(WorkerDossier, WorkerDossier.user_id == User.id)
                .where(
                    User.is_active.is_(True),
                    User.deleted_at.is_(None),
                    UserProfile.open_to_work.is_(True),
                    UserProfile.pdpl_recruitment_consent.is_(True),
                )
            )
        ).all()

        matched: list[dict[str, Any]] = []
        for cand_user, prof, dossier in rows:
            cand_prov = prof.temporary_province_code or prof.permanent_province_code
            cand_ward = prof.temporary_ward_code or prof.permanent_ward_code
            cand_kcn = prof.preferred_industrial_zone_code
            cand_lat, cand_lng = await EmployerService._resolve_coords(
                db,
                province_code=cand_prov,
                ward_code=cand_ward,
                kcn_code=cand_kcn,
            )
            dist_km: float | None = None
            if (
                job_lat is not None
                and job_lng is not None
                and cand_lat is not None
                and cand_lng is not None
            ):
                dist_km = haversine_km(job_lat, job_lng, cand_lat, cand_lng)

            c_tier = dossier.worker_tier if dossier else "formal_professional"
            c_shifts = list(dossier.shift_preferences or []) if dossier else []
            c_skills = list(dossier.practical_skills or []) if dossier else []
            c_licenses = list(dossier.licenses_and_certs or []) if dossier else []
            c_years = int(dossier.years_practical_exp or 0) if dossier else 0
            c_salary = dossier.expected_salary_vnd if dossier else None
            c_avail = dossier.availability_status if dossier else "negotiable"

            eval_res = score_candidate_against_job(
                job=job,
                candidate_tier=c_tier,
                candidate_shifts=c_shifts,
                candidate_skills=c_skills,
                candidate_licenses=c_licenses,
                candidate_years_exp=c_years,
                candidate_expected_salary=c_salary,
                candidate_availability=c_avail,
                distance_km=dist_km,
                same_province=(cand_prov == job.province_code),
                strict_tier=strict_tier,
                strict_licenses=strict_licenses,
            )
            if eval_res is None:
                continue

            area_label = await LocationService.format_address_summary(
                db,
                province_code=cand_prov,
                ward_code=cand_ward,
                industrial_zone_code=cand_kcn,
            )
            # STRICT TIER-1 REDACTION: ZERO phone/email/street/CCCD
            matched.append(
                {
                    "candidate_user_id": str(cand_user.id),
                    "candidate_code": f"UV-{cand_user.id.hex[:6].upper()}",
                    "display_name": mask_candidate_name(cand_user.full_name),
                    "area_label": area_label or "Việt Nam",
                    "distance_km": dist_km,
                    "worker_tier": c_tier,
                    "availability_status": c_avail,
                    "shift_preferences": c_shifts,
                    "practical_skills": c_skills,
                    "licenses_and_certs": c_licenses,
                    "years_practical_exp": c_years,
                    "expected_salary_vnd": c_salary,
                    "match_score": eval_res["match_score"],
                    "match_reasons": eval_res["match_reasons"],
                    "missing_criteria": eval_res["missing_criteria"],
                }
            )

        matched.sort(
            key=lambda x: (-x["match_score"], x["distance_km"] is None, x["distance_km"] or 9999.0)
        )
        return {
            "job": await cls._serialize_job(db, job),
            "candidates": matched,
        }
