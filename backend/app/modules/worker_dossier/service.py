"""Service layer for Phase 12 Stage 2: Worker Dossier, AES-256-GCM CCCD Vault & Legal PDF."""

import uuid
from datetime import UTC, date, datetime
from typing import Any

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import AppException
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.location.service import LocationService
from app.modules.profile.models import Experience, UserProfile
from app.modules.worker_dossier.models import WorkerDossier
from app.modules.worker_dossier.pii_vault import UserCCCDVault, validate_cccd_number

WORKER_TIER_OPTIONS = [
    {
        "code": "unskilled_general",
        "label_vi": "Lao động phổ thông / Chưa có tay nghề",
        "desc_vi": (
            "Công nhân dây chuyền, đóng gói, bốc xếp, tạp vụ, phụ bếp, bảo vệ, học việc ngay."
        ),
    },
    {
        "code": "skilled_trade",
        "label_vi": "Lao động có tay nghề chuyên biệt",
        "desc_vi": "Thợ hàn, điện công nghiệp, may mặc, đứng máy CNC, lái xe nâng/xe tải, cơ khí.",
    },
    {
        "code": "multi_skilled",
        "label_vi": "Lao động đa kỹ năng",
        "desc_vi": (
            "Đảm nhận linh hoạt nhiều công đoạn (kho vận + xe nâng, bảo trì điện nước + cơ khí...)."
        ),
    },
    {
        "code": "formal_professional",
        "label_vi": "Chuyên môn nghiệp vụ / Đào tạo chính quy",
        "desc_vi": "Kỹ sư, kế toán, hành chính nhân sự, IT, quản lý sản xuất, chuyên viên.",
    },
]

SHIFT_OPTIONS = [
    {"code": "day_shift", "label_vi": "Giờ hành chính / Ca ngày"},
    {"code": "night_shift", "label_vi": "Làm được ca đêm"},
    {"code": "rotating_shift", "label_vi": "Xoay ca (ca 1 / ca 2 / ca 3)"},
    {"code": "overtime_ok", "label_vi": "Sẵn sàng tăng ca"},
]

AVAILABILITY_OPTIONS = [
    {"code": "immediate", "label_vi": "Đi làm ngay"},
    {"code": "within_7_days", "label_vi": "Trong vòng 7 ngày"},
    {"code": "within_30_days", "label_vi": "Trong vòng 30 ngày"},
    {"code": "negotiable", "label_vi": "Trao đổi khi phỏng vấn"},
]

EDUCATION_OPTIONS = [
    {"code": "thcs", "label_vi": "Trung học cơ sở (THCS)"},
    {"code": "thpt", "label_vi": "Trung học phổ thông (THPT)"},
    {"code": "trung_cap", "label_vi": "Trung cấp nghề"},
    {"code": "cao_dang", "label_vi": "Cao đẳng"},
    {"code": "dai_hoc", "label_vi": "Đại học"},
    {"code": "sau_dai_hoc", "label_vi": "Sau đại học"},
    {"code": "other", "label_vi": "Khác / Đào tạo tại chỗ"},
]

LICENSE_OPTIONS = [
    {"code": "bang_a1", "label_vi": "Bằng lái xe máy A1"},
    {"code": "bang_b2", "label_vi": "Bằng lái ô tô B1/B2"},
    {"code": "bang_c", "label_vi": "Bằng lái xe tải hạng C"},
    {"code": "bang_fc", "label_vi": "Bằng đầu kéo FC"},
    {"code": "xe_nang", "label_vi": "Chứng chỉ vận hành xe nâng"},
    {"code": "atld", "label_vi": "Chứng chỉ An toàn lao động (ATLĐ)"},
    {"code": "pccc", "label_vi": "Chứng chỉ PCCC cơ sở"},
    {"code": "han_3g", "label_vi": "Chứng chỉ Hàn 3G/6G"},
    {"code": "dien_cn", "label_vi": "Chứng chỉ Điện công nghiệp"},
]

PRACTICAL_SKILL_OPTIONS = [
    {"code": "van_hanh_may", "label_vi": "Đứng máy / Vận hành dây chuyền"},
    {"code": "lap_rap_dien_tu", "label_vi": "Lắp ráp linh kiện điện tử"},
    {"code": "kiem_tra_qc", "label_vi": "Kiểm tra chất lượng (QC/KCS)"},
    {"code": "kho_van_boc_xep", "label_vi": "Kho vận / Đóng gói / Bốc xếp"},
    {"code": "may_cong_nghiep", "label_vi": "May công nghiệp / Da giày"},
    {"code": "co_khi_han", "label_vi": "Cơ khí / Hàn cắt / Tiện phay"},
    {"code": "bao_tri_dien_nuoc", "label_vi": "Bảo trì điện nước / HVAC"},
    {"code": "lai_xe_giao_hang", "label_vi": "Lái xe / Giao nhận hàng hóa"},
    {"code": "bep_phuc_vu", "label_vi": "Bếp công nghiệp / Phục vụ F&B"},
    {"code": "bao_ve_ve_sinh", "label_vi": "Bảo vệ / Vệ sinh công nghiệp"},
]

GENDER_LABELS = {"male": "Nam", "female": "Nữ", "other": "Khác"}


class UpsertWorkerDossierRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    worker_tier: str = Field(
        default="unskilled_general",
        pattern=r"^(unskilled_general|skilled_trade|multi_skilled|formal_professional)$",
    )
    phone_number: str | None = Field(default=None, max_length=24)
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, pattern=r"^(male|female|other)$")
    ethnicity: str = Field(default="Kinh", min_length=1, max_length=40)
    education_level: str = Field(default="thpt", max_length=32)
    shift_preferences: list[str] = Field(default_factory=list, max_length=10)
    availability_status: str = Field(
        default="immediate",
        pattern=r"^(immediate|within_7_days|within_30_days|negotiable)$",
    )
    expected_salary_vnd: int | None = Field(default=None, ge=0, le=500_000_000)
    licenses_and_certs: list[str] = Field(default_factory=list, max_length=20)
    practical_skills: list[str] = Field(default_factory=list, max_length=30)
    years_practical_exp: int = Field(default=0, ge=0, le=50)
    health_status_note: str | None = Field(default=None, max_length=120)
    desired_job_note: str | None = Field(default=None, max_length=300)
    # Optional AES-256-GCM CCCD vault update
    cccd_number: str | None = Field(default=None, max_length=20)
    clear_cccd_vault: bool = False
    cccd_issue_date: date | None = None
    cccd_issue_place: str | None = Field(default=None, max_length=160)


class ExportWorkerPdfRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_company: str | None = Field(default=None, max_length=200)
    desired_position: str | None = Field(default=None, max_length=150)


class ToggleOpenToWorkRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    open_to_work: bool


class WorkerDossierService:
    @staticmethod
    def catalog_payload() -> dict[str, Any]:
        return {
            "worker_tiers": WORKER_TIER_OPTIONS,
            "shifts": SHIFT_OPTIONS,
            "availability": AVAILABILITY_OPTIONS,
            "education_levels": EDUCATION_OPTIONS,
            "licenses": LICENSE_OPTIONS,
            "practical_skills": PRACTICAL_SKILL_OPTIONS,
        }

    @staticmethod
    async def _get_or_create(db: AsyncSession, user_id: uuid.UUID) -> WorkerDossier:
        row = await db.scalar(select(WorkerDossier).where(WorkerDossier.user_id == user_id))
        if row is None:
            now = datetime.now(UTC)
            row = WorkerDossier(
                id=uuid.uuid4(),
                user_id=user_id,
                created_at=now,
                updated_at=now,
            )
            db.add(row)
            await db.flush()
        return row

    @staticmethod
    def _serialize(row: WorkerDossier) -> dict[str, Any]:
        return {
            "id": str(row.id),
            "worker_tier": row.worker_tier,
            "phone_number": row.phone_number,
            "date_of_birth": row.date_of_birth.isoformat() if row.date_of_birth else None,
            "gender": row.gender,
            "ethnicity": row.ethnicity,
            "education_level": row.education_level,
            "shift_preferences": list(row.shift_preferences or []),
            "availability_status": row.availability_status,
            "expected_salary_vnd": row.expected_salary_vnd,
            "licenses_and_certs": list(row.licenses_and_certs or []),
            "practical_skills": list(row.practical_skills or []),
            "years_practical_exp": int(row.years_practical_exp or 0),
            "health_status_note": row.health_status_note,
            "desired_job_note": row.desired_job_note,
            "has_cccd_vault": bool(row.has_cccd_vault),
            "cccd_masked_preview": row.cccd_masked_preview if row.has_cccd_vault else None,
            "cccd_issue_date": row.cccd_issue_date.isoformat() if row.cccd_issue_date else None,
            "cccd_issue_place": row.cccd_issue_place,
        }

    @classmethod
    async def get_my_dossier(
        cls,
        db: AsyncSession,
        user: User,
    ) -> dict[str, Any]:
        row = await cls._get_or_create(db, user.id)
        profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
        perm_summary = None
        temp_summary = None
        if profile:
            perm_summary = await LocationService.format_address_summary(
                db,
                province_code=profile.permanent_province_code,
                ward_code=profile.permanent_ward_code,
            )
            temp_summary = await LocationService.format_address_summary(
                db,
                province_code=profile.temporary_province_code or profile.permanent_province_code,
                ward_code=profile.temporary_ward_code or profile.permanent_ward_code,
                industrial_zone_code=profile.preferred_industrial_zone_code,
            )
        from app.modules.profile.service import ProfileService

        locked, lock_company, lock_start = await ProfileService.get_active_hired_employment(
            db, user.id
        )
        await db.commit()
        return {
            "dossier": cls._serialize(row),
            "address_summary": {
                "permanent": (
                    f"{profile.permanent_street}, {perm_summary}"
                    if profile and profile.permanent_street and perm_summary
                    else (perm_summary or (profile.location if profile else None))
                ),
                "temporary": (
                    f"{profile.temporary_street}, {temp_summary}"
                    if profile and profile.temporary_street and temp_summary
                    else (temp_summary or (profile.location if profile else None))
                ),
                "open_to_work": (
                    False if locked else (bool(profile.open_to_work) if profile else False)
                ),
                "open_to_work_locked": locked,
                "open_to_work_lock_company": lock_company,
                "open_to_work_lock_start_date": lock_start.isoformat() if lock_start else None,
            },
            "catalog": cls.catalog_payload(),
        }

    @classmethod
    async def upsert_my_dossier(
        cls,
        db: AsyncSession,
        user: User,
        payload: UpsertWorkerDossierRequest,
        *,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        row = await cls._get_or_create(db, user.id)
        row.worker_tier = payload.worker_tier
        row.phone_number = (payload.phone_number or "").strip() or None
        row.date_of_birth = payload.date_of_birth
        row.gender = payload.gender
        row.ethnicity = payload.ethnicity.strip() or "Kinh"
        row.education_level = payload.education_level
        row.shift_preferences = list(dict.fromkeys(payload.shift_preferences))
        row.availability_status = payload.availability_status
        row.expected_salary_vnd = payload.expected_salary_vnd
        row.licenses_and_certs = list(dict.fromkeys(payload.licenses_and_certs))
        row.practical_skills = list(dict.fromkeys(payload.practical_skills))
        row.years_practical_exp = payload.years_practical_exp
        row.health_status_note = (payload.health_status_note or "").strip() or None
        row.desired_job_note = (payload.desired_job_note or "").strip() or None
        row.cccd_issue_date = payload.cccd_issue_date
        row.cccd_issue_place = (payload.cccd_issue_place or "").strip() or None
        row.updated_at = datetime.now(UTC)

        if payload.clear_cccd_vault:
            UserCCCDVault.delete_cccd(user_id=user.id, settings=settings)
            row.has_cccd_vault = False
            row.cccd_masked_preview = None
            row.cccd_vault_file_name = None
        elif payload.cccd_number and payload.cccd_number.strip():
            try:
                validate_cccd_number(payload.cccd_number)
            except ValueError as exc:
                raise AppException(
                    code="INVALID_CCCD_FORMAT",
                    message=str(exc),
                    status_code=status.HTTP_400_BAD_REQUEST,
                ) from None
            file_name, masked = UserCCCDVault.write_cccd(
                user_id=user.id,
                cccd_number=payload.cccd_number,
                settings=settings,
            )
            row.has_cccd_vault = True
            row.cccd_masked_preview = masked
            row.cccd_vault_file_name = file_name

        await AuditService.log_event(
            db,
            action="worker_dossier.updated",
            resource_type="worker_dossier",
            user_id=user.id,
            resource_id=row.id,
            metadata={
                "worker_tier": row.worker_tier,
                "has_cccd_vault": row.has_cccd_vault,
                "skills_count": len(row.practical_skills or []),
            },
        )
        await db.commit()
        return await cls.get_my_dossier(db, user)

    @classmethod
    async def toggle_open_to_work(
        cls,
        db: AsyncSession,
        user: User,
        payload: ToggleOpenToWorkRequest,
    ) -> dict[str, Any]:
        from fastapi import status

        from app.core.exceptions import AppException
        from app.modules.profile.service import ProfileService

        profile = await ProfileService.initialize_empty_profile(db, user.id)
        locked, lock_company, _ = await ProfileService.get_active_hired_employment(db, user.id)
        if locked and payload.open_to_work:
            raise AppException(
                code="OPEN_TO_WORK_LOCKED_HIRED",
                message=(
                    f"Bạn đã trúng tuyển tại {lock_company}. Vui lòng cập nhật ngày kết thúc "
                    "làm việc tại mục Kinh nghiệm trong Hồ sơ cá nhân trước khi bật lại."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )
        if payload.open_to_work:
            profile.pdpl_recruitment_consent = True
            if profile.pdpl_consent_at is None:
                profile.pdpl_consent_at = datetime.now(UTC)
            profile.open_to_work = True
        else:
            profile.open_to_work = False
        await db.commit()
        return await cls.get_my_dossier(db, user)

    @classmethod
    async def delete_my_cccd(
        cls,
        db: AsyncSession,
        user: User,
        *,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        row = await cls._get_or_create(db, user.id)
        UserCCCDVault.delete_cccd(user_id=user.id, settings=settings)
        row.has_cccd_vault = False
        row.cccd_masked_preview = None
        row.cccd_vault_file_name = None
        row.updated_at = datetime.now(UTC)
        await AuditService.log_event(
            db,
            action="worker_dossier.cccd_deleted",
            resource_type="worker_dossier",
            user_id=user.id,
            resource_id=row.id,
            metadata={"deleted": True},
        )
        await db.commit()
        return {"deleted": True, "has_cccd_vault": False}

    @classmethod
    async def export_my_legal_pdf(
        cls,
        db: AsyncSession,
        user: User,
        req: ExportWorkerPdfRequest,
        *,
        settings: Settings | None = None,
    ) -> bytes:
        from app.modules.worker_dossier.pdf_dossier import build_vn_worker_dossier_pdf

        row = await cls._get_or_create(db, user.id)
        profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
        exp_rows = list(
            (
                await db.scalars(
                    select(Experience)
                    .where(Experience.user_id == user.id)
                    .order_by(Experience.start_date.desc())
                )
            ).all()
        )

        # Decrypt owner's CCCD in memory ONLY for their own PDF export
        cccd_plaintext = (
            UserCCCDVault.read_cccd(
                user_id=user.id,
                vault_file_name=row.cccd_vault_file_name,
                settings=settings,
            )
            if row.has_cccd_vault
            else None
        )

        perm_base = (
            await LocationService.format_address_summary(
                db,
                province_code=profile.permanent_province_code,
                ward_code=profile.permanent_ward_code,
            )
            if profile
            else None
        )
        temp_base = (
            await LocationService.format_address_summary(
                db,
                province_code=profile.temporary_province_code or profile.permanent_province_code,
                ward_code=profile.temporary_ward_code or profile.permanent_ward_code,
            )
            if profile
            else None
        )
        perm_full = (
            f"{profile.permanent_street}, {perm_base}"
            if profile and profile.permanent_street and perm_base
            else (perm_base or (profile.location if profile else None))
        )
        temp_full = (
            f"{profile.temporary_street}, {temp_base}"
            if profile and profile.temporary_street and temp_base
            else (temp_base or perm_full)
        )

        tier_map = {x["code"]: x["label_vi"] for x in WORKER_TIER_OPTIONS}
        shift_map = {x["code"]: x["label_vi"] for x in SHIFT_OPTIONS}
        avail_map = {x["code"]: x["label_vi"] for x in AVAILABILITY_OPTIONS}
        edu_map = {x["code"]: x["label_vi"] for x in EDUCATION_OPTIONS}
        lic_map = {x["code"]: x["label_vi"] for x in LICENSE_OPTIONS}
        skill_map = {x["code"]: x["label_vi"] for x in PRACTICAL_SKILL_OPTIONS}

        pdf_bytes = build_vn_worker_dossier_pdf(
            {
                "full_name": user.full_name,
                "email": user.email,
                "phone_number": row.phone_number,
                "date_of_birth": row.date_of_birth,
                "gender_label": GENDER_LABELS.get(row.gender or "", ""),
                "ethnicity": row.ethnicity,
                "education_label": edu_map.get(row.education_level, row.education_level),
                "worker_tier_label": tier_map.get(row.worker_tier, row.worker_tier),
                "shift_labels": [shift_map.get(s, s) for s in (row.shift_preferences or [])],
                "availability_label": avail_map.get(
                    row.availability_status, row.availability_status
                ),
                "skill_labels": [skill_map.get(s, s) for s in (row.practical_skills or [])],
                "license_labels": [lic_map.get(c, c) for c in (row.licenses_and_certs or [])],
                "years_practical_exp": row.years_practical_exp,
                "expected_salary_vnd": row.expected_salary_vnd,
                "health_status_note": row.health_status_note,
                "desired_job_note": row.desired_job_note,
                "target_company": (req.target_company or "").strip() or None,
                "desired_position": (req.desired_position or "").strip()
                or (profile.target_role if profile else None),
                "current_role": profile.current_role if profile else None,
                "permanent_address": perm_full,
                "temporary_address": temp_full,
                "cccd_plaintext": cccd_plaintext,
                "cccd_issue_date": row.cccd_issue_date,
                "cccd_issue_place": row.cccd_issue_place,
                "experiences": [
                    {
                        "company": e.company,
                        "position": e.position,
                        "start_date": e.start_date.strftime("%m/%Y"),
                        "end_date": e.end_date.strftime("%m/%Y") if e.end_date else None,
                    }
                    for e in exp_rows
                ],
            }
        )

        await AuditService.log_event(
            db,
            action="worker_dossier.pdf_exported",
            resource_type="worker_dossier",
            user_id=user.id,
            resource_id=row.id,
            metadata={"has_cccd_embedded": bool(cccd_plaintext)},
        )
        await db.commit()
        return pdf_bytes
