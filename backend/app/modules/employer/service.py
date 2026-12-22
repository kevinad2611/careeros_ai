"""Service layer for Phase 12 Stage 3: Employer KYC, 3-Tier PII-Safe Search & Invitations."""

import re
import uuid
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.employer.models import EmployerAccount, InterviewInvitation
from app.modules.location.models import VnAdminProvince, VnAdminWard, VnIndustrialZone
from app.modules.location.service import LocationService, haversine_km
from app.modules.profile.models import Experience, UserProfile
from app.modules.worker_dossier.models import WorkerDossier

_TAX_CODE_RE = re.compile(r"^\d{10}(-\d{3})?$")


def mask_candidate_name(full_name: str) -> str:
    """Anonymize candidate name for Tier-1 discovery (e.g. 'Trần Mạnh Hùng' -> 'T. M. Hùng')."""
    parts = [p for p in (full_name or "").strip().split() if p]
    if len(parts) <= 1:
        return parts[0] if parts else "Ứng viên"
    initials = " ".join(f"{p[0].upper()}." for p in parts[:-1])
    return f"{initials} {parts[-1]}"


class RegisterEmployerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company_name: str = Field(..., min_length=3, max_length=200)
    tax_code: str = Field(..., min_length=10, max_length=14)
    legal_representative: str | None = Field(default=None, max_length=150)
    business_sector: str | None = Field(default=None, max_length=200)
    business_type: str = Field(
        default="factory",
        pattern=r"^(factory|enterprise|workshop|logistics_warehouse|service_retail)$",
    )
    contact_person: str = Field(..., min_length=2, max_length=120)
    contact_phone: str = Field(..., min_length=8, max_length=24)
    contact_email: str = Field(..., min_length=5, max_length=160)
    province_code: str = Field(..., min_length=2, max_length=16)
    ward_code: str | None = Field(default=None, max_length=24)
    industrial_zone_code: str | None = Field(default=None, max_length=48)
    street_address: str | None = Field(default=None, max_length=255)


class CreateInvitationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_user_id: uuid.UUID
    job_posting_id: uuid.UUID | None = None
    position_title: str = Field(..., min_length=2, max_length=160)
    salary_offer_text: str = Field(..., min_length=2, max_length=120)
    shift_info: str | None = Field(default=None, max_length=160)
    interview_location: str = Field(..., min_length=4, max_length=255)
    interview_time_text: str = Field(..., min_length=3, max_length=120)
    message: str | None = Field(default=None, max_length=1000)


class CandidateRespondRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: str = Field(..., pattern=r"^(accept|decline)$")
    candidate_note: str | None = Field(default=None, max_length=300)
    report_scam: bool = False


WORK_SCHEDULE_LABELS_VI: dict[str, str] = {
    "office_hours": "Giờ hành chính (8h–17h)",
    "day_shift": "Ca ngày",
    "night_shift": "Ca đêm",
    "rotating_shift": "Xoay ca (Ca 1 / Ca 2 / Ca 3)",
    "overtime_ok": "Sẵn sàng tăng ca (OT)",
    "flexible_part_time": "Linh hoạt / Bán thời gian",
}


def format_shift_info_vi(raw: str | None) -> str | None:
    """Translate raw English/snake_case schedule codes into clean Vietnamese labels."""
    if not raw or not raw.strip():
        return None
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    translated = [WORK_SCHEDULE_LABELS_VI.get(p, p) for p in parts]
    return ", ".join(translated)


class UpdateInvitationOutcomeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: str = Field(..., pattern=r"^(interviewed|hired|employment_ended|rejected|revoked)$")
    start_work_date: date | None = None
    end_work_date: date | None = None


class AdminReviewKycRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: str = Field(..., pattern=r"^(verified|rejected|suspended)$")
    notes: str = Field(..., min_length=5, max_length=500)


class EmployerService:
    @staticmethod
    def _serialize_employer(
        emp: EmployerAccount,
        *,
        location_summary: str | None = None,
    ) -> dict[str, Any]:
        return {
            "id": str(emp.id),
            "owner_user_id": str(emp.owner_user_id),
            "company_name": emp.company_name or "",
            "tax_code": emp.tax_code or "",
            "legal_representative": emp.legal_representative or "",
            "business_sector": emp.business_sector or "",
            "business_type": emp.business_type,
            "contact_person": emp.contact_person,
            "contact_phone": emp.contact_phone,
            "contact_email": emp.contact_email,
            "province_code": emp.province_code,
            "ward_code": emp.ward_code,
            "industrial_zone_code": emp.industrial_zone_code,
            "street_address": emp.street_address,
            "location_summary": location_summary,
            "kyc_status": emp.kyc_status,
            "kyc_notes": emp.kyc_notes,
            "gpkd_file_name": emp.gpkd_file_name,
            "kyc_verification_method": emp.kyc_verification_method,
            "kyc_ocr_result": emp.kyc_ocr_result,
            "kyc_match_report": emp.kyc_match_report,
            "verified_at": emp.verified_at.isoformat() if emp.verified_at else None,
            "created_at": emp.created_at.isoformat(),
        }

    @classmethod
    async def get_my_employer(
        cls,
        db: AsyncSession,
        user: User,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any] | None:
        emp = employer or await db.scalar(
            select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
        )
        if emp is None:
            return None
        loc_sum = await LocationService.format_address_summary(
            db,
            province_code=emp.province_code,
            ward_code=emp.ward_code,
            industrial_zone_code=emp.industrial_zone_code,
        )
        return cls._serialize_employer(emp, location_summary=loc_sum)

    @classmethod
    async def register_or_update_employer(
        cls,
        db: AsyncSession,
        user: User,
        payload: RegisterEmployerRequest,
    ) -> dict[str, Any]:
        clean_tax = payload.tax_code.strip()
        if not _TAX_CODE_RE.match(clean_tax):
            raise AppException(
                code="INVALID_TAX_CODE",
                message="Mã số thuế doanh nghiệp phải gồm 10 chữ số (hoặc 10 chữ số + -XXX).",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        await LocationService.ensure_seeded(db)
        prov = await db.scalar(
            select(VnAdminProvince).where(VnAdminProvince.code == payload.province_code)
        )
        if prov is None:
            raise AppException(
                code="INVALID_PROVINCE_CODE",
                message="Mã Tỉnh/Thành phố không hợp lệ.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        dup_tax = await db.scalar(
            select(EmployerAccount).where(
                EmployerAccount.tax_code == clean_tax,
                EmployerAccount.owner_user_id != user.id,
            )
        )
        if dup_tax is not None:
            raise AppException(
                code="TAX_CODE_ALREADY_REGISTERED",
                message="Mã số thuế này đã được đăng ký bởi tài khoản doanh nghiệp khác.",
                status_code=status.HTTP_409_CONFLICT,
            )

        now = datetime.now(UTC)
        emp = await db.scalar(
            select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
        )
        if emp is None:
            emp = EmployerAccount(
                id=uuid.uuid4(),
                owner_user_id=user.id,
                company_name=payload.company_name.strip(),
                tax_code=clean_tax,
                legal_representative=(payload.legal_representative or "").strip() or None,
                business_sector=(payload.business_sector or "").strip() or None,
                business_type=payload.business_type,
                contact_person=payload.contact_person.strip(),
                contact_phone=payload.contact_phone.strip(),
                contact_email=payload.contact_email.strip(),
                province_code=payload.province_code,
                ward_code=payload.ward_code or None,
                industrial_zone_code=payload.industrial_zone_code or None,
                street_address=(payload.street_address or "").strip() or None,
                kyc_status="pending",
                created_at=now,
                updated_at=now,
            )
            db.add(emp)
        else:
            core_legal_changed = (
                (emp.tax_code or "") != clean_tax
                or (emp.company_name or "").strip().lower() != payload.company_name.strip().lower()
                or (
                    payload.legal_representative is not None
                    and (emp.legal_representative or "").strip().lower()
                    != payload.legal_representative.strip().lower()
                )
            )
            emp.company_name = payload.company_name.strip()
            emp.tax_code = clean_tax
            emp.legal_representative = (payload.legal_representative or "").strip() or None
            emp.business_sector = (payload.business_sector or "").strip() or None
            emp.business_type = payload.business_type
            emp.contact_person = payload.contact_person.strip()
            emp.contact_phone = payload.contact_phone.strip()
            emp.contact_email = payload.contact_email.strip()
            emp.province_code = payload.province_code
            emp.ward_code = payload.ward_code or None
            emp.industrial_zone_code = payload.industrial_zone_code or None
            emp.street_address = (payload.street_address or "").strip() or None
            if emp.kyc_status == "draft" or (emp.kyc_status == "verified" and core_legal_changed):
                emp.kyc_status = "pending"
                emp.verified_at = None
                emp.verified_by = None
            emp.updated_at = now

        await AuditService.log_event(
            db,
            action="employer.profile_saved",
            resource_type="employer_account",
            user_id=user.id,
            resource_id=emp.id,
            metadata={"tax_code": emp.tax_code, "kyc_status": emp.kyc_status},
        )
        await db.commit()
        loc_sum = await LocationService.format_address_summary(
            db,
            province_code=emp.province_code,
            ward_code=emp.ward_code,
            industrial_zone_code=emp.industrial_zone_code,
        )
        return cls._serialize_employer(emp, location_summary=loc_sum)

    @staticmethod
    async def _require_verified_employer(
        db: AsyncSession,
        user: User,
        *,
        employer: EmployerAccount | None = None,
    ) -> EmployerAccount:
        emp = employer
        if emp is None:
            emp = await db.scalar(
                select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
            )
        if emp is None:
            raise AppException(
                code="EMPLOYER_NOT_REGISTERED",
                message="Vui lòng đăng ký thông tin doanh nghiệp trước.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        if emp.kyc_status != "verified":
            raise AppException(
                code="EMPLOYER_KYC_REQUIRED",
                message=(
                    "Tài khoản doanh nghiệp đang chờ xác thực MST (KYC). "
                    "Chỉ doanh nghiệp đã xác thực mới được tìm ứng viên và gửi lời mời phỏng vấn."
                ),
                status_code=status.HTTP_403_FORBIDDEN,
            )
        return emp

    @staticmethod
    async def _resolve_coords(
        db: AsyncSession,
        *,
        province_code: str | None,
        ward_code: str | None,
        kcn_code: str | None,
    ) -> tuple[Decimal | None, Decimal | None]:
        if kcn_code:
            iz = await db.scalar(select(VnIndustrialZone).where(VnIndustrialZone.code == kcn_code))
            if iz and iz.center_lat is not None and iz.center_lng is not None:
                return iz.center_lat, iz.center_lng
        if ward_code:
            w = await db.scalar(select(VnAdminWard).where(VnAdminWard.code == ward_code))
            if w and w.center_lat is not None and w.center_lng is not None:
                return w.center_lat, w.center_lng
        if province_code:
            p = await db.scalar(
                select(VnAdminProvince).where(VnAdminProvince.code == province_code)
            )
            if p and p.center_lat is not None and p.center_lng is not None:
                return p.center_lat, p.center_lng
        return None, None

    @classmethod
    async def search_local_candidates(
        cls,
        db: AsyncSession,
        user: User,
        *,
        employer: EmployerAccount | None = None,
        province_code: str | None = None,
        ward_code: str | None = None,
        industrial_zone_code: str | None = None,
        radius_km: int = 30,
        worker_tier: str | None = None,
        skill_code: str | None = None,
        license_code: str | None = None,
    ) -> list[dict[str, Any]]:
        """Tier-1 PII-Safe Candidate Discovery (STRICTLY hides phone, email, street, CCCD)."""
        from app.modules.employer.billing_service import EmployerBillingService

        emp = await cls._require_verified_employer(db, user, employer=employer)
        await EmployerBillingService.require_active_candidate_access(db, emp.id, consume_one=False)
        await EmployerBillingService.require_active_candidate_access(db, emp.id, consume_one=False)
        origin_lat, origin_lng = await cls._resolve_coords(
            db,
            province_code=province_code or emp.province_code,
            ward_code=ward_code or emp.ward_code,
            kcn_code=industrial_zone_code or emp.industrial_zone_code,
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

        results: list[dict[str, Any]] = []
        for cand_user, prof, dossier in rows:
            cand_prov = prof.temporary_province_code or prof.permanent_province_code
            cand_ward = prof.temporary_ward_code or prof.permanent_ward_code
            cand_kcn = prof.preferred_industrial_zone_code

            if province_code and cand_prov != province_code:
                continue
            if ward_code and cand_ward != ward_code:
                continue
            if industrial_zone_code and cand_kcn != industrial_zone_code:
                continue

            c_tier = dossier.worker_tier if dossier else "formal_professional"
            c_skills = list(dossier.practical_skills or []) if dossier else []
            c_licenses = list(dossier.licenses_and_certs or []) if dossier else []
            c_shifts = list(dossier.shift_preferences or []) if dossier else []

            if worker_tier and c_tier != worker_tier:
                continue
            if skill_code and skill_code not in c_skills:
                continue
            if license_code and license_code not in c_licenses:
                continue

            cand_lat, cand_lng = await cls._resolve_coords(
                db,
                province_code=cand_prov,
                ward_code=cand_ward,
                kcn_code=cand_kcn,
            )
            dist_km: float | None = None
            if (
                origin_lat is not None
                and origin_lng is not None
                and cand_lat is not None
                and cand_lng is not None
            ):
                dist_km = haversine_km(origin_lat, origin_lng, cand_lat, cand_lng)
                if radius_km > 0 and dist_km > radius_km:
                    continue

            area_label = await LocationService.format_address_summary(
                db,
                province_code=cand_prov,
                ward_code=cand_ward,
                industrial_zone_code=cand_kcn,
            )
            # STRICT TIER-1 REDACTION: ZERO phone, email, street address, or CCCD
            results.append(
                {
                    "candidate_user_id": str(cand_user.id),
                    "candidate_code": f"UV-{cand_user.id.hex[:6].upper()}",
                    "display_name": mask_candidate_name(cand_user.full_name),
                    "area_label": area_label or "Việt Nam",
                    "distance_km": dist_km,
                    "current_role": prof.current_role,
                    "target_role": prof.target_role,
                    "worker_tier": c_tier,
                    "availability_status": (
                        dossier.availability_status if dossier else "negotiable"
                    ),
                    "shift_preferences": c_shifts,
                    "practical_skills": c_skills,
                    "licenses_and_certs": c_licenses,
                    "years_practical_exp": int(dossier.years_practical_exp or 0) if dossier else 0,
                    "expected_salary_vnd": dossier.expected_salary_vnd if dossier else None,
                    "commute_radius_km": int(prof.commute_radius_km or 15),
                }
            )

        results.sort(key=lambda r: (r["distance_km"] is None, r["distance_km"] or 9999.0))
        return results

    @classmethod
    async def send_invitation(
        cls,
        db: AsyncSession,
        user: User,
        payload: CreateInvitationRequest,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any]:
        from app.modules.employer.billing_service import EmployerBillingService

        emp = await cls._require_verified_employer(db, user, employer=employer)
        await EmployerBillingService.require_active_candidate_access(db, emp.id, consume_one=True)
        cand_prof = await db.scalar(
            select(UserProfile).where(
                UserProfile.user_id == payload.candidate_user_id,
                UserProfile.open_to_work.is_(True),
                UserProfile.pdpl_recruitment_consent.is_(True),
            )
        )
        if cand_prof is None:
            raise AppException(
                code="CANDIDATE_NOT_AVAILABLE",
                message="Ứng viên này chưa bật trạng thái tìm việc hoặc đã tắt chia sẻ hồ sơ.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        now = datetime.now(UTC)
        inv = InterviewInvitation(
            id=uuid.uuid4(),
            employer_id=emp.id,
            job_posting_id=payload.job_posting_id,
            candidate_user_id=payload.candidate_user_id,
            position_title=payload.position_title.strip(),
            salary_offer_text=payload.salary_offer_text.strip(),
            shift_info=format_shift_info_vi(payload.shift_info),
            interview_location=payload.interview_location.strip(),
            interview_time_text=payload.interview_time_text.strip(),
            message=(payload.message or "").strip() or None,
            status="pending",
            contact_shared=False,
            created_at=now,
            updated_at=now,
        )
        db.add(inv)
        await AuditService.log_event(
            db,
            action="employer.invitation_sent",
            resource_type="interview_invitation",
            user_id=user.id,
            resource_id=inv.id,
            metadata={"employer_id": str(emp.id), "position": inv.position_title},
        )
        await db.commit()
        return {"id": str(inv.id), "status": inv.status, "contact_shared": False}

    @classmethod
    async def list_employer_invitations(
        cls,
        db: AsyncSession,
        user: User,
        *,
        employer: EmployerAccount | None = None,
    ) -> list[dict[str, Any]]:
        emp = employer or await db.scalar(
            select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
        )
        if emp is None:
            return []
        rows = (
            await db.execute(
                select(InterviewInvitation, User, WorkerDossier)
                .join(User, User.id == InterviewInvitation.candidate_user_id)
                .outerjoin(WorkerDossier, WorkerDossier.user_id == User.id)
                .where(InterviewInvitation.employer_id == emp.id)
                .order_by(InterviewInvitation.created_at.desc())
            )
        ).all()

        out: list[dict[str, Any]] = []
        for inv, cand_user, dossier in rows:
            # STRICT PDPL 2026: Contact PII is visible ONLY during active interview coordination
            # (accepted / interviewed). Once hired, employment_ended, rejected, or revoked,
            # PII is immediately redacted/revoked on the recruitment portal.
            can_see_contact = bool(inv.contact_shared and inv.status in {"accepted", "interviewed"})
            out.append(
                {
                    "id": str(inv.id),
                    "candidate_code": f"UV-{cand_user.id.hex[:6].upper()}",
                    "candidate_name": (
                        cand_user.full_name
                        if can_see_contact
                        else mask_candidate_name(cand_user.full_name)
                    ),
                    "candidate_phone": (
                        (dossier.phone_number if dossier else None) if can_see_contact else None
                    ),
                    "candidate_email": cand_user.email if can_see_contact else None,
                    "position_title": inv.position_title,
                    "salary_offer_text": inv.salary_offer_text,
                    "shift_info": format_shift_info_vi(inv.shift_info),
                    "interview_location": inv.interview_location,
                    "interview_time_text": inv.interview_time_text,
                    "status": inv.status,
                    "contact_shared": can_see_contact,
                    "candidate_note": inv.candidate_note,
                    "start_work_date": (
                        inv.start_work_date.isoformat() if inv.start_work_date else None
                    ),
                    "end_work_date": (inv.end_work_date.isoformat() if inv.end_work_date else None),
                    "created_at": inv.created_at.isoformat(),
                }
            )
        return out

    @classmethod
    async def update_invitation_outcome(
        cls,
        db: AsyncSession,
        user: User,
        invitation_id: uuid.UUID,
        payload: UpdateInvitationOutcomeRequest,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any]:
        emp = await cls._require_verified_employer(db, user, employer=employer)
        inv = await db.scalar(
            select(InterviewInvitation).where(
                InterviewInvitation.id == invitation_id,
                InterviewInvitation.employer_id == emp.id,
            )
        )
        if inv is None:
            raise AppException(
                code="INVITATION_NOT_FOUND",
                message="Không tìm thấy lời mời phỏng vấn.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        inv.status = payload.status
        # PDPL 2026: Revoke portal PII once recruitment outcome is finalized
        # (hired, employment_ended, rejected, revoked).
        if payload.status in {"hired", "employment_ended", "rejected", "revoked"}:
            inv.contact_shared = False

        # On HIRED: record start_work_date, auto-sync Experience into candidate profile,
        # and automatically turn off open_to_work until employment ends.
        if payload.status == "hired":
            effective_start = payload.start_work_date or inv.start_work_date or date.today()
            inv.start_work_date = effective_start

            if inv.linked_experience_id is None:
                exp_id = uuid.uuid4()
                db.add(
                    Experience(
                        id=exp_id,
                        user_id=inv.candidate_user_id,
                        company=emp.company_name,
                        position=inv.position_title,
                        start_date=effective_start,
                        end_date=None,
                        is_current=True,
                        description=(
                            f"Trúng tuyển qua CareerOS AI tại {emp.company_name} "
                            f"(MST: {emp.tax_code}). Mức lương: {inv.salary_offer_text}. "
                            f"Địa điểm: {inv.interview_location}."
                        ),
                        sort_order=0,
                    )
                )
                inv.linked_experience_id = exp_id

            cand_prof = await db.scalar(
                select(UserProfile).where(UserProfile.user_id == inv.candidate_user_id)
            )
            if cand_prof is not None:
                cand_prof.open_to_work = False

        elif payload.status == "employment_ended":
            effective_end = payload.end_work_date or date.today()
            inv.end_work_date = effective_end
            if inv.linked_experience_id is not None:
                exp_row = await db.scalar(
                    select(Experience).where(Experience.id == inv.linked_experience_id)
                )
                if exp_row is not None:
                    exp_row.is_current = False
                    exp_row.end_date = effective_end
            cand_prof = await db.scalar(
                select(UserProfile).where(UserProfile.user_id == inv.candidate_user_id)
            )
            if cand_prof is not None and cand_prof.pdpl_recruitment_consent:
                cand_prof.open_to_work = True

        inv.updated_at = datetime.now(UTC)
        await db.commit()
        return {
            "id": str(inv.id),
            "status": inv.status,
            "contact_shared": inv.contact_shared,
            "start_work_date": inv.start_work_date.isoformat() if inv.start_work_date else None,
            "end_work_date": inv.end_work_date.isoformat() if inv.end_work_date else None,
            "linked_experience_id": (
                str(inv.linked_experience_id) if inv.linked_experience_id else None
            ),
        }

    @classmethod
    async def list_candidate_invitations(
        cls,
        db: AsyncSession,
        user: User,
    ) -> list[dict[str, Any]]:
        rows = (
            await db.execute(
                select(InterviewInvitation, EmployerAccount)
                .join(EmployerAccount, EmployerAccount.id == InterviewInvitation.employer_id)
                .where(InterviewInvitation.candidate_user_id == user.id)
                .order_by(InterviewInvitation.created_at.desc())
            )
        ).all()
        return [
            {
                "id": str(inv.id),
                "company_name": emp.company_name,
                "tax_code": emp.tax_code,
                "kyc_verified": emp.kyc_status == "verified",
                "contact_person": emp.contact_person,
                "contact_phone": emp.contact_phone,
                "contact_email": emp.contact_email,
                "position_title": inv.position_title,
                "salary_offer_text": inv.salary_offer_text,
                "shift_info": format_shift_info_vi(inv.shift_info),
                "interview_location": inv.interview_location,
                "interview_time_text": inv.interview_time_text,
                "message": inv.message,
                "status": inv.status,
                "contact_shared": inv.contact_shared,
                "candidate_note": inv.candidate_note,
                "start_work_date": (
                    inv.start_work_date.isoformat() if inv.start_work_date else None
                ),
                "end_work_date": (inv.end_work_date.isoformat() if inv.end_work_date else None),
                "responded_at": inv.responded_at.isoformat() if inv.responded_at else None,
                "reported_scam": inv.reported_scam,
                "created_at": inv.created_at.isoformat(),
            }
            for inv, emp in rows
        ]

    @classmethod
    async def candidate_respond_invitation(
        cls,
        db: AsyncSession,
        user: User,
        invitation_id: uuid.UUID,
        payload: CandidateRespondRequest,
    ) -> dict[str, Any]:
        inv = await db.scalar(
            select(InterviewInvitation).where(
                InterviewInvitation.id == invitation_id,
                InterviewInvitation.candidate_user_id == user.id,
            )
        )
        if inv is None:
            raise AppException(
                code="INVITATION_NOT_FOUND",
                message="Không tìm thấy lời mời phỏng vấn.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        now = datetime.now(UTC)
        if payload.action == "accept":
            inv.status = "accepted"
            inv.contact_shared = True
        else:
            inv.status = "declined"
            inv.contact_shared = False
        inv.candidate_note = (payload.candidate_note or "").strip() or None
        inv.reported_scam = bool(payload.report_scam)
        inv.responded_at = now
        inv.updated_at = now

        await AuditService.log_event(
            db,
            action="candidate.invitation_responded",
            resource_type="interview_invitation",
            user_id=user.id,
            resource_id=inv.id,
            metadata={"status": inv.status, "reported_scam": inv.reported_scam},
        )
        await db.commit()
        return {
            "id": str(inv.id),
            "status": inv.status,
            "contact_shared": inv.contact_shared,
            "reported_scam": inv.reported_scam,
        }

    # ── Control Panel Admin KYC Governance ──

    @classmethod
    async def list_admin_employers(
        cls,
        db: AsyncSession,
        *,
        kyc_status: str | None = None,
    ) -> list[dict[str, Any]]:
        stmt = select(EmployerAccount).order_by(EmployerAccount.created_at.desc())
        if kyc_status:
            stmt = stmt.where(EmployerAccount.kyc_status == kyc_status)
        rows = list((await db.scalars(stmt)).all())
        out: list[dict[str, Any]] = []
        for emp in rows:
            loc_sum = await LocationService.format_address_summary(
                db,
                province_code=emp.province_code,
                ward_code=emp.ward_code,
                industrial_zone_code=emp.industrial_zone_code,
            )
            out.append(cls._serialize_employer(emp, location_summary=loc_sum))
        return out

    @classmethod
    async def review_employer_kyc(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        employer_id: uuid.UUID,
        payload: AdminReviewKycRequest,
    ) -> dict[str, Any]:
        emp = await db.get(EmployerAccount, employer_id)
        if emp is None:
            raise AppException(
                code="EMPLOYER_NOT_FOUND",
                message="Không tìm thấy hồ sơ doanh nghiệp.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        before = {"kyc_status": emp.kyc_status}
        now = datetime.now(UTC)
        emp.kyc_status = payload.decision
        emp.kyc_notes = payload.notes.strip()
        emp.verified_by = ctx.user.id
        emp.verified_at = now if payload.decision == "verified" else None
        emp.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action=f"employer.kyc.{payload.decision}",
            resource_type="employer_account",
            resource_id=str(emp.id),
            before=before,
            after={"kyc_status": emp.kyc_status, "tax_code": emp.tax_code},
            reason=payload.notes.strip(),
        )
        await db.commit()
        loc_sum = await LocationService.format_address_summary(
            db,
            province_code=emp.province_code,
            ward_code=emp.ward_code,
            industrial_zone_code=emp.industrial_zone_code,
        )
        return cls._serialize_employer(emp, location_summary=loc_sum)
