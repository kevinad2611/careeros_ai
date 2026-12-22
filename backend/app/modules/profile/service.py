import contextlib
import uuid
from datetime import date
from decimal import Decimal
from typing import Any

from fastapi import status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.core.storage import R2StorageClient
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.auth.schemas import UserClass
from app.modules.profile.avatar import validate_and_process_avatar
from app.modules.profile.models import (
    Certification,
    Education,
    Experience,
    Skill,
    UserProfile,
    UserSkill,
)
from app.modules.profile.schemas import (
    CertificationItem,
    EducationItem,
    ExperienceItem,
    ProfileResponse,
    ProfileUpdateRequest,
    SkillItem,
    SkillProficiency,
)
from app.modules.profile.taxonomy import derive_legacy_user_class


class ProfileService:
    """Public service interface for SF-02 User Profile module."""

    @staticmethod
    async def initialize_empty_profile(
        db: AsyncSession,
        user_id: uuid.UUID,
        *,
        industry_group_code: str | None = None,
        industry_sector_code: str | None = None,
        specialization_code: str | None = None,
        career_goal_intent: str | None = None,
    ) -> UserProfile:
        existing = await db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
        if existing is not None:
            return existing

        profile = UserProfile(
            id=uuid.uuid4(),
            user_id=user_id,
            industry_group_code=industry_group_code,
            industry_sector_code=industry_sector_code,
            specialization_code=specialization_code,
            career_goal_intent=career_goal_intent,
            completeness_score=15 if (industry_group_code or career_goal_intent) else 10,
        )
        db.add(profile)
        await db.flush()
        return profile

    @staticmethod
    async def get_user_taxonomy(
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> tuple[str | None, str | None, str | None]:
        """Lightweight read-only helper for cross-module taxonomy access (Auth, Resume, Career)."""
        try:
            result = await db.execute(
                select(
                    UserProfile.industry_group_code,
                    UserProfile.industry_sector_code,
                    UserProfile.specialization_code,
                ).where(UserProfile.user_id == user_id)
            )
            row = result.first() if result is not None else None
            if row is None:
                return None, None, None
            g, s, sp = row[0], row[1], row[2]
            return (
                g if isinstance(g, str) else None,
                s if isinstance(s, str) else None,
                sp if isinstance(sp, str) else None,
            )
        except Exception:
            return None, None, None

    @staticmethod
    def calculate_completeness_score(
        *,
        full_name: str,
        title: str | None,
        current_role: str | None,
        target_role: str | None,
        bio: str | None,
        experiences_count: int,
        educations_count: int,
        skills_count: int,
        certifications_count: int,
        industry_group_code: str | None = None,
    ) -> int:
        # Step 1 (Personal & Positioning): up to 30%
        step1_score = 0
        if full_name.strip():
            step1_score += 10
        if industry_group_code and industry_group_code.strip():
            step1_score += 5
        if title and title.strip():
            step1_score += 5
        if current_role and current_role.strip():
            step1_score += 5
        if target_role and target_role.strip():
            step1_score += 5
        if bio and bio.strip():
            step1_score += 5
        score = min(step1_score, 30)

        # Steps 2..5: 25% + 15% + 20% + 10% = 70%
        if experiences_count > 0:
            score += 25
        if educations_count > 0:
            score += 15
        if skills_count > 0:
            score += 20
        if certifications_count > 0:
            score += 10
        return min(score, 100)

    @staticmethod
    async def get_active_hired_employment(
        db: AsyncSession,
        user_id: uuid.UUID,
        *,
        experiences: list[Any] | None = None,
    ) -> tuple[bool, str | None, date | None]:
        """Return (locked, company_name, start_work_date) if candidate is actively hired.

        A candidate hired via CareerOS AI has open_to_work locked OFF until they
        update their Experience for that company with a non-null end_date and is_current=False.
        """
        from app.modules.employer.models import EmployerAccount, InterviewInvitation

        raw_rows = (
            await db.execute(
                select(InterviewInvitation, EmployerAccount)
                .join(EmployerAccount, EmployerAccount.id == InterviewInvitation.employer_id)
                .where(
                    InterviewInvitation.candidate_user_id == user_id,
                    InterviewInvitation.status == "hired",
                )
                .order_by(InterviewInvitation.updated_at.desc())
            )
        ).all()
        hired_rows = [
            row
            for row in raw_rows
            if isinstance(row, tuple)
            and len(row) == 2
            and isinstance(row[0], InterviewInvitation)
            and isinstance(row[1], EmployerAccount)
        ]
        if not hired_rows:
            return False, None, None

        exp_rows = (
            list(experiences)
            if experiences is not None
            else list(
                (await db.scalars(select(Experience).where(Experience.user_id == user_id))).all()
            )
        )
        exp_by_id = {e.id: e for e in exp_rows if getattr(e, "id", None) is not None}

        for inv, emp in hired_rows:
            matched_exp = (
                exp_by_id.get(inv.linked_experience_id)
                if inv.linked_experience_id is not None
                else None
            )
            if matched_exp is None:
                norm_emp = emp.company_name.strip().lower()
                matched_exp = next(
                    (e for e in exp_rows if e.company.strip().lower() == norm_emp),
                    None,
                )
            # Unlocked ONLY when the candidate recorded an explicit end_date & unchecked is_current
            if matched_exp is not None and not matched_exp.is_current and matched_exp.end_date:
                # Two-way sync: transition employer invitation to employment_ended & revoke PII
                if inv.status == "hired":
                    inv.status = "employment_ended"
                    inv.end_work_date = matched_exp.end_date
                    inv.contact_shared = False
                continue
            return True, emp.company_name, inv.start_work_date

        return False, None, None

    @classmethod
    async def get_full_profile(cls, db: AsyncSession, user: User) -> ProfileResponse:
        profile = await cls.initialize_empty_profile(db, user.id)

        exp_rows = (
            await db.scalars(
                select(Experience)
                .where(Experience.user_id == user.id)
                .order_by(Experience.start_date.desc(), Experience.sort_order.asc())
            )
        ).all()

        edu_rows = (
            await db.scalars(
                select(Education)
                .where(Education.user_id == user.id)
                .order_by(Education.end_year.desc().nullsfirst())
            )
        ).all()

        cert_rows = (
            await db.scalars(
                select(Certification)
                .where(Certification.user_id == user.id)
                .order_by(Certification.issue_date.desc().nullslast())
            )
        ).all()

        skill_rows = (
            await db.execute(
                select(
                    Skill.name,
                    Skill.category,
                    UserSkill.proficiency,
                    UserSkill.years_of_experience,
                )
                .join(UserSkill, UserSkill.skill_id == Skill.id)
                .where(UserSkill.user_id == user.id)
                .order_by(Skill.name.asc())
            )
        ).all()

        experiences = [
            ExperienceItem(
                id=row.id,
                company=row.company,
                position=row.position,
                start_date=row.start_date,
                end_date=row.end_date,
                is_current=row.is_current,
                description=row.description,
            )
            for row in exp_rows
        ]
        educations = [
            EducationItem(
                id=row.id,
                institution=row.institution,
                degree=row.degree,
                field_of_study=row.field_of_study,
                start_year=row.start_year,
                end_year=row.end_year,
            )
            for row in edu_rows
        ]
        certifications = [
            CertificationItem(
                id=row.id,
                name=row.name,
                issuer=row.issuer,
                issue_date=row.issue_date,
                expiry_date=row.expiry_date,
                credential_url=row.credential_url,
            )
            for row in cert_rows
        ]
        skills = [
            SkillItem(
                name=row.name,
                category=row.category,
                proficiency=SkillProficiency(row.proficiency),
                years_of_experience=Decimal(str(row.years_of_experience)),
            )
            for row in skill_rows
        ]

        locked, lock_company, lock_start = await cls.get_active_hired_employment(
            db, user.id, experiences=experiences
        )
        effective_open_to_work = False if locked else bool(profile.open_to_work)

        return ProfileResponse(
            full_name=user.full_name,
            title=profile.title,
            user_class=UserClass(user.user_class),
            current_role=profile.current_role,
            target_role=profile.target_role,
            location=profile.location,
            bio=profile.bio,
            linkedin_url=profile.linkedin_url,
            github_url=profile.github_url,
            avatar_url=profile.avatar_url,
            industry_group_code=profile.industry_group_code,
            industry_sector_code=profile.industry_sector_code,
            specialization_code=profile.specialization_code,
            career_goal_intent=profile.career_goal_intent,
            primary_occupation_id=profile.primary_occupation_id,
            permanent_province_code=profile.permanent_province_code,
            permanent_ward_code=profile.permanent_ward_code,
            permanent_street=profile.permanent_street,
            same_as_permanent_address=bool(profile.same_as_permanent_address),
            temporary_province_code=profile.temporary_province_code,
            temporary_ward_code=profile.temporary_ward_code,
            temporary_street=profile.temporary_street,
            preferred_industrial_zone_code=profile.preferred_industrial_zone_code,
            commute_radius_km=int(profile.commute_radius_km or 15),
            open_to_work=effective_open_to_work,
            open_to_work_locked=locked,
            open_to_work_lock_company=lock_company,
            open_to_work_lock_start_date=lock_start,
            pdpl_recruitment_consent=bool(profile.pdpl_recruitment_consent),
            pdpl_consent_at=profile.pdpl_consent_at,
            experiences=experiences,
            educations=educations,
            skills=skills,
            certifications=certifications,
            completeness_score=profile.completeness_score,
        )

    @staticmethod
    async def get_avatar_object_key(db: AsyncSession, user_id: uuid.UUID) -> str | None:
        return await db.scalar(
            select(UserProfile.avatar_object_key).where(UserProfile.user_id == user_id)
        )

    @classmethod
    async def upload_avatar(
        cls,
        db: AsyncSession,
        user: User,
        data: bytes,
        *,
        storage_client: R2StorageClient | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ProfileResponse:
        processed_bytes, content_type = validate_and_process_avatar(data)
        storage = storage_client or R2StorageClient()
        profile = await cls.initialize_empty_profile(db, user.id)
        old_key = profile.avatar_object_key

        new_key = f"avatars/{user.id}/{uuid.uuid4()}.png"
        avatar_url = storage.upload_bytes(
            object_key=new_key,
            data=processed_bytes,
            content_type=content_type,
        )
        profile.avatar_url = avatar_url
        profile.avatar_object_key = new_key
        await db.flush()

        if old_key and old_key != new_key:
            with contextlib.suppress(Exception):
                storage.delete_object(old_key)

        await AuditService.log_event(
            db,
            action="profile.avatar_updated",
            resource_type="user_profile",
            user_id=user.id,
            resource_id=profile.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={"size_bytes": len(processed_bytes), "content_type": content_type},
        )
        await db.commit()
        return await cls.get_full_profile(db, user)

    @classmethod
    async def delete_avatar(
        cls,
        db: AsyncSession,
        user: User,
        *,
        storage_client: R2StorageClient | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ProfileResponse:
        storage = storage_client or R2StorageClient()
        profile = await cls.initialize_empty_profile(db, user.id)
        old_key = profile.avatar_object_key

        profile.avatar_url = None
        profile.avatar_object_key = None
        await db.flush()

        if old_key:
            with contextlib.suppress(Exception):
                storage.delete_object(old_key)

        await AuditService.log_event(
            db,
            action="profile.avatar_removed",
            resource_type="user_profile",
            user_id=user.id,
            resource_id=profile.id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return await cls.get_full_profile(db, user)

    @classmethod
    async def update_full_profile(
        cls,
        db: AsyncSession,
        user: User,
        payload: ProfileUpdateRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ProfileResponse:
        from app.modules.auth.service import AuthService

        resolved_user_class = payload.user_class or UserClass(
            derive_legacy_user_class(
                payload.industry_group_code,
                payload.industry_sector_code,
                payload.specialization_code,
            )
        )
        await AuthService.update_user_identity(
            db,
            user=user,
            full_name=payload.full_name,
            user_class=resolved_user_class,
        )

        profile = await cls.initialize_empty_profile(db, user.id)
        profile.title = payload.title
        profile.current_role = payload.current_role
        profile.target_role = payload.target_role
        profile.location = payload.location
        profile.bio = payload.bio
        profile.linkedin_url = payload.linkedin_url
        profile.github_url = payload.github_url
        profile.industry_group_code = payload.industry_group_code
        profile.industry_sector_code = payload.industry_sector_code
        profile.specialization_code = payload.specialization_code
        if payload.career_goal_intent is not None:
            profile.career_goal_intent = payload.career_goal_intent
        if payload.primary_occupation_id is not None:
            profile.primary_occupation_id = payload.primary_occupation_id

        # Phase 12 Stage 1: Structured 2-tier VN residence & PDPL 2026 consent
        profile.permanent_province_code = payload.permanent_province_code or None
        profile.permanent_ward_code = payload.permanent_ward_code or None
        profile.permanent_street = (payload.permanent_street or "").strip() or None
        profile.same_as_permanent_address = payload.same_as_permanent_address
        if payload.same_as_permanent_address:
            profile.temporary_province_code = profile.permanent_province_code
            profile.temporary_ward_code = profile.permanent_ward_code
            profile.temporary_street = profile.permanent_street
        else:
            profile.temporary_province_code = payload.temporary_province_code or None
            profile.temporary_ward_code = payload.temporary_ward_code or None
            profile.temporary_street = (payload.temporary_street or "").strip() or None

        profile.preferred_industrial_zone_code = payload.preferred_industrial_zone_code or None
        profile.commute_radius_km = payload.commute_radius_km
        # PDPL 2026: open_to_work requires explicit recruitment consent
        profile.pdpl_recruitment_consent = payload.pdpl_recruitment_consent
        if payload.pdpl_recruitment_consent and profile.pdpl_consent_at is None:
            from datetime import UTC, datetime

            profile.pdpl_consent_at = datetime.now(UTC)
        elif not payload.pdpl_recruitment_consent:
            profile.pdpl_consent_at = None
        profile.open_to_work = bool(payload.open_to_work and payload.pdpl_recruitment_consent)

        # Auto-derive display location summary from structured 2-tier address if set
        active_prov = profile.temporary_province_code or profile.permanent_province_code
        active_ward = profile.temporary_ward_code or profile.permanent_ward_code
        if active_prov or active_ward or profile.preferred_industrial_zone_code:
            from app.modules.location.service import LocationService

            derived_loc = await LocationService.format_address_summary(
                db,
                province_code=active_prov,
                ward_code=active_ward,
                industrial_zone_code=profile.preferred_industrial_zone_code,
            )
            if derived_loc:
                profile.location = derived_loc

        # Capture previous hired-lock state BEFORE replacing experiences
        was_locked, _, _ = await cls.get_active_hired_employment(db, user.id)

        # Replace experiences, educations, certifications atomically for current user
        from app.modules.employer.models import InterviewInvitation

        ended_end_date_by_exp: dict[uuid.UUID, date] = {}
        try:
            ended_raw = (
                await db.execute(
                    select(
                        InterviewInvitation.linked_experience_id,
                        InterviewInvitation.end_work_date,
                    ).where(
                        InterviewInvitation.candidate_user_id == user.id,
                        InterviewInvitation.status == "employment_ended",
                        InterviewInvitation.linked_experience_id.is_not(None),
                        InterviewInvitation.end_work_date.is_not(None),
                    )
                )
            ).all()
            for row in ended_raw:
                if (
                    isinstance(row, tuple)
                    and len(row) == 2
                    and isinstance(row[0], uuid.UUID)
                    and isinstance(row[1], date)
                ):
                    ended_end_date_by_exp[row[0]] = row[1]
        except Exception:
            ended_end_date_by_exp = {}

        await db.execute(delete(Experience).where(Experience.user_id == user.id))
        saved_experiences: list[ExperienceItem] = []
        for idx, exp in enumerate(payload.experiences):
            exp_id = exp.id or uuid.uuid4()
            # Enforce consistency: an ended employment record cannot revert to is_current=True
            if exp_id in ended_end_date_by_exp and (exp.is_current or exp.end_date is None):
                enforced_end = ended_end_date_by_exp[exp_id]
                exp = exp.model_copy(update={"is_current": False, "end_date": enforced_end})
            db.add(
                Experience(
                    id=exp_id,
                    user_id=user.id,
                    company=exp.company,
                    position=exp.position,
                    start_date=exp.start_date,
                    end_date=exp.end_date,
                    is_current=exp.is_current,
                    description=exp.description,
                    sort_order=idx,
                )
            )
            saved_experiences.append(exp.model_copy(update={"id": exp_id}))

        await db.flush()
        locked, lock_company, lock_start = await cls.get_active_hired_employment(
            db, user.id, experiences=saved_experiences
        )
        if locked and payload.open_to_work:
            raise AppException(
                code="OPEN_TO_WORK_LOCKED_HIRED",
                message=(
                    f"Bạn đã trúng tuyển tại {lock_company}. Vui lòng cập nhật ngày kết thúc "
                    "làm việc tại mục Kinh nghiệm (Bước 2) trước khi bật lại Đang tìm việc."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )
        if locked:
            profile.open_to_work = False
        elif was_locked and not locked and profile.pdpl_recruitment_consent:
            # Candidate just recorded an end_date for their hired company -> auto-restore!
            profile.open_to_work = True

        await db.execute(delete(Education).where(Education.user_id == user.id))
        saved_educations: list[EducationItem] = []
        for edu in payload.educations:
            edu_id = edu.id or uuid.uuid4()
            db.add(
                Education(
                    id=edu_id,
                    user_id=user.id,
                    institution=edu.institution,
                    degree=edu.degree,
                    field_of_study=edu.field_of_study,
                    start_year=edu.start_year,
                    end_year=edu.end_year,
                )
            )
            saved_educations.append(edu.model_copy(update={"id": edu_id}))

        await db.execute(delete(Certification).where(Certification.user_id == user.id))
        saved_certifications: list[CertificationItem] = []
        for cert in payload.certifications:
            cert_id = cert.id or uuid.uuid4()
            db.add(
                Certification(
                    id=cert_id,
                    user_id=user.id,
                    name=cert.name,
                    issuer=cert.issuer,
                    issue_date=cert.issue_date,
                    expiry_date=cert.expiry_date,
                    credential_url=cert.credential_url,
                )
            )
            saved_certifications.append(cert.model_copy(update={"id": cert_id}))

        # Deduplicate skills by normalized name and upsert into skills + user_skills
        await db.execute(delete(UserSkill).where(UserSkill.user_id == user.id))
        deduped_skills: dict[str, SkillItem] = {}
        for skill_item in payload.skills:
            norm = skill_item.name.strip().lower()
            deduped_skills[norm] = skill_item

        saved_skills: list[SkillItem] = []
        for norm, skill_item in deduped_skills.items():
            skill_record = await db.scalar(select(Skill).where(Skill.normalized_name == norm))
            if skill_record is None:
                skill_record = Skill(
                    id=uuid.uuid4(),
                    name=skill_item.name,
                    normalized_name=norm,
                    category=skill_item.category,
                )
                db.add(skill_record)
                await db.flush()

            db.add(
                UserSkill(
                    id=uuid.uuid4(),
                    user_id=user.id,
                    skill_id=skill_record.id,
                    proficiency=skill_item.proficiency.value,
                    years_of_experience=skill_item.years_of_experience,
                )
            )
            saved_skills.append(skill_item)

        profile.completeness_score = cls.calculate_completeness_score(
            full_name=payload.full_name,
            title=payload.title,
            current_role=payload.current_role,
            target_role=payload.target_role,
            bio=payload.bio,
            experiences_count=len(saved_experiences),
            educations_count=len(saved_educations),
            skills_count=len(saved_skills),
            certifications_count=len(saved_certifications),
            industry_group_code=payload.industry_group_code,
        )

        await AuditService.log_event(
            db,
            action="profile.updated",
            resource_type="user_profile",
            user_id=user.id,
            resource_id=profile.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "completeness_score": profile.completeness_score,
                "skills_count": len(saved_skills),
            },
        )
        await db.commit()

        # Group D1: Non-blocking vi -> en source registration (never loses saved Vietnamese data)
        if profile.bio or profile.title:
            with contextlib.suppress(Exception):
                from app.modules.i18n.schemas import SaveSourceContentRequest
                from app.modules.i18n.service import BilingualContentService

                for fname, fval in (("title", profile.title), ("bio", profile.bio)):
                    if fval and fval.strip():
                        await BilingualContentService.save_vietnamese_source(
                            db,
                            user=user,
                            req=SaveSourceContentRequest(
                                entity_type="user_profile",
                                entity_id=profile.id,
                                field_name=fname,
                                value_vi=fval.strip(),
                                is_sensitive=False,
                                protected_terms=[user.full_name] if user.full_name else [],
                            ),
                        )

        return ProfileResponse(
            full_name=user.full_name,
            title=profile.title,
            user_class=UserClass(user.user_class),
            current_role=profile.current_role,
            target_role=profile.target_role,
            location=profile.location,
            bio=profile.bio,
            linkedin_url=profile.linkedin_url,
            github_url=profile.github_url,
            avatar_url=profile.avatar_url,
            industry_group_code=profile.industry_group_code,
            industry_sector_code=profile.industry_sector_code,
            specialization_code=profile.specialization_code,
            career_goal_intent=profile.career_goal_intent,
            primary_occupation_id=profile.primary_occupation_id,
            permanent_province_code=profile.permanent_province_code,
            permanent_ward_code=profile.permanent_ward_code,
            permanent_street=profile.permanent_street,
            same_as_permanent_address=bool(profile.same_as_permanent_address),
            temporary_province_code=profile.temporary_province_code,
            temporary_ward_code=profile.temporary_ward_code,
            temporary_street=profile.temporary_street,
            preferred_industrial_zone_code=profile.preferred_industrial_zone_code,
            commute_radius_km=int(profile.commute_radius_km or 15),
            open_to_work=False if locked else bool(profile.open_to_work),
            open_to_work_locked=locked,
            open_to_work_lock_company=lock_company,
            open_to_work_lock_start_date=lock_start,
            pdpl_recruitment_consent=bool(profile.pdpl_recruitment_consent),
            pdpl_consent_at=profile.pdpl_consent_at,
            experiences=saved_experiences,
            educations=saved_educations,
            skills=saved_skills,
            certifications=saved_certifications,
            completeness_score=profile.completeness_score,
        )
