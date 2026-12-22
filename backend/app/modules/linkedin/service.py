import re
import uuid
from datetime import UTC, date, datetime

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.ai_gateway.schemas import AIFeature, PromptSpec
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.linkedin.models import LinkedInImport
from app.modules.linkedin.schemas import (
    LinkedInDiffSummary,
    LinkedInImportResponse,
    LinkedInSyncRequest,
    NormalizedLinkedInProfileLLMOutput,
)
from app.modules.profile.schemas import (
    CertificationItem,
    EducationItem,
    ExperienceItem,
    ProfileUpdateRequest,
    SkillItem,
    SkillProficiency,
)
from app.modules.profile.service import ProfileService
from app.modules.resume.parser import validate_and_parse_resume
from app.modules.subscription.quota import require_entitlement
from app.modules.subscription.schemas import SubscriptionTier


def _parse_iso_date_or_default(value: str | None, fallback: date | None = None) -> date | None:
    if not value:
        return fallback
    cleaned = value.strip()
    m = re.match(r"^(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", cleaned)
    if not m:
        return fallback
    year = max(1970, min(2035, int(m.group(1))))
    month = max(1, min(12, int(m.group(2) or 1)))
    day = max(1, min(28, int(m.group(3) or 1)))
    return date(year, month, day)


class LinkedInService:
    """Growth v2.1 Release 2.3 — LinkedIn Profile Import, Diff & Sync (FR-301..303)."""

    def __init__(self, ai_gateway: AIGatewayService | None = None) -> None:
        self._ai_gateway = ai_gateway or AIGatewayService()

    async def import_from_text(
        self,
        db: AsyncSession,
        user: User,
        *,
        raw_text: str,
        source_type: str,
        linkedin_url: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> LinkedInImportResponse:
        await require_entitlement(
            db,
            user.id,
            flag="linkedin_import",
            required_tier=SubscriptionTier.MONTHLY_PREMIUM,
            message=(
                "Tính năng Nhập & Đồng bộ hồ sơ LinkedIn yêu cầu Gói Premium Tháng "
                "(99.000 VNĐ/30 ngày) hoặc Professional (299.000 VNĐ/30 ngày)."
            ),
        )
        cleaned_text = raw_text.strip()
        if len(cleaned_text) < 40:
            raise AppException(
                code="LINKEDIN_CONTENT_TOO_SHORT",
                message="LinkedIn profile content is too short to parse.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        prompt_spec = PromptSpec(
            role=(
                "Structured Profile Normalization Engine converting LinkedIn exports "
                "into CareerOS schema."
            ),
            context={"linkedin_raw_text": cleaned_text[:12000]},
            task=(
                "Extract and normalize headline, location, summary, skills, experiences "
                "(with ISO YYYY-MM-DD dates), educations, and certifications strictly from "
                "linkedin_raw_text."
            ),
            constraints=[
                "NEVER invent experiences, companies, skills, degrees, or certifications.",
                (
                    "Format start_date and end_date as YYYY-MM-DD "
                    "(use YYYY-MM-01 when day is missing)."
                ),
                "Deduplicate skills cleanly.",
            ],
            output_schema=NormalizedLinkedInProfileLLMOutput.model_json_schema(),
            validation=["All extracted entries must be clearly grounded in linkedin_raw_text."],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.LINKEDIN_NORMALIZE,
            prompt_spec=prompt_spec,
            response_schema=NormalizedLinkedInProfileLLMOutput,
            billable=True,
        )
        normalized = gateway_res.data
        profile = await ProfileService.get_full_profile(db, user)
        diff = self._compute_diff(profile, normalized)

        now = datetime.now(UTC)
        row = LinkedInImport(
            id=uuid.uuid4(),
            user_id=user.id,
            source_type=source_type,
            linkedin_url=linkedin_url.strip() if linkedin_url else None,
            raw_char_count=len(cleaned_text),
            normalized_data=normalized.model_dump(mode="json"),
            diff_summary=diff.model_dump(mode="json"),
            status="pending_sync",
            created_at=now,
        )
        db.add(row)
        await db.flush()

        await AuditService.log_event(
            db,
            action="linkedin.imported",
            resource_type="linkedin_import",
            user_id=user.id,
            resource_id=row.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={"source_type": source_type, "new_skills": len(diff.new_skills)},
        )
        await db.commit()
        return self._map_row(row)

    async def import_from_pdf(
        self,
        db: AsyncSession,
        user: User,
        *,
        file_name: str,
        file_bytes: bytes,
        linkedin_url: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> LinkedInImportResponse:
        parsed = validate_and_parse_resume(file_name=file_name, data=file_bytes)
        return await self.import_from_text(
            db,
            user,
            raw_text=parsed.raw_text,
            source_type="pdf_export",
            linkedin_url=linkedin_url,
            ip_address=ip_address,
            user_agent=user_agent,
        )

    async def sync_to_profile(
        self,
        db: AsyncSession,
        user: User,
        import_id: uuid.UUID,
        payload: LinkedInSyncRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> LinkedInImportResponse:
        await require_entitlement(
            db,
            user.id,
            flag="linkedin_import",
            required_tier=SubscriptionTier.MONTHLY_PREMIUM,
            message=(
                "Tính năng Đồng bộ hồ sơ LinkedIn yêu cầu Gói Premium Tháng "
                "(99.000 VNĐ/30 ngày) hoặc Professional (299.000 VNĐ/30 ngày)."
            ),
        )
        row = await db.scalar(
            select(LinkedInImport).where(
                LinkedInImport.id == import_id,
                LinkedInImport.user_id == user.id,
            )
        )
        if row is None:
            raise AppException(
                code="LINKEDIN_IMPORT_NOT_FOUND",
                message="LinkedIn import record not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        normalized = NormalizedLinkedInProfileLLMOutput.model_validate(row.normalized_data)
        current = await ProfileService.get_full_profile(db, user)

        # Merge experiences without duplicating (company + position case-insensitive)
        merged_exps = list(current.experiences)
        if payload.sync_experiences:
            seen_exp = {
                (e.company.strip().lower(), e.position.strip().lower()) for e in merged_exps
            }
            for item in normalized.experiences:
                key = (item.company.strip().lower(), item.position.strip().lower())
                if key not in seen_exp:
                    start_dt = _parse_iso_date_or_default(item.start_date, date(2020, 1, 1))
                    end_dt = None if item.is_current else _parse_iso_date_or_default(item.end_date)
                    if start_dt is not None:
                        merged_exps.append(
                            ExperienceItem(
                                company=item.company,
                                position=item.position,
                                start_date=start_dt,
                                end_date=end_dt,
                                is_current=item.is_current,
                                description=item.description,
                            )
                        )
                        seen_exp.add(key)

        merged_edus = list(current.educations)
        if payload.sync_educations:
            seen_edu = {
                (e.institution.strip().lower(), e.degree.strip().lower()) for e in merged_edus
            }
            for item in normalized.educations:
                key = (item.institution.strip().lower(), item.degree.strip().lower())
                if key not in seen_edu:
                    merged_edus.append(
                        EducationItem(
                            institution=item.institution,
                            degree=item.degree,
                            field_of_study=item.field_of_study,
                            start_year=item.start_year,
                            end_year=item.end_year,
                        )
                    )
                    seen_edu.add(key)

        merged_skills = list(current.skills)
        if payload.sync_skills:
            seen_skill = {s.name.strip().lower() for s in merged_skills}
            for sk in normalized.skills:
                if sk.strip() and sk.strip().lower() not in seen_skill:
                    merged_skills.append(
                        SkillItem(name=sk.strip()[:100], proficiency=SkillProficiency.INTERMEDIATE)
                    )
                    seen_skill.add(sk.strip().lower())

        merged_certs = list(current.certifications)
        if payload.sync_certifications:
            seen_cert = {c.name.strip().lower() for c in merged_certs}
            for item in normalized.certifications:
                if item.name.strip().lower() not in seen_cert:
                    merged_certs.append(
                        CertificationItem(
                            name=item.name,
                            issuer=item.issuer,
                            issue_date=_parse_iso_date_or_default(item.issue_date),
                        )
                    )
                    seen_cert.add(item.name.strip().lower())

        update_req = ProfileUpdateRequest(
            full_name=current.full_name,
            title=(
                normalized.headline
                if payload.sync_profile_fields and normalized.headline
                else current.title
            ),
            current_role=current.current_role,
            target_role=current.target_role,
            location=(
                normalized.location
                if payload.sync_profile_fields and normalized.location
                else current.location
            ),
            bio=(
                normalized.summary
                if payload.sync_profile_fields and normalized.summary
                else current.bio
            ),
            linkedin_url=row.linkedin_url or current.linkedin_url,
            github_url=current.github_url,
            industry_group_code=current.industry_group_code,
            industry_sector_code=current.industry_sector_code,
            specialization_code=current.specialization_code,
            experiences=merged_exps,
            educations=merged_edus,
            skills=merged_skills,
            certifications=merged_certs,
        )

        await ProfileService.update_full_profile(
            db,
            user,
            update_req,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        row.status = "synced"
        row.synced_at = datetime.now(UTC)
        await db.commit()
        return self._map_row(row)

    async def list_imports(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> list[LinkedInImportResponse]:
        rows_res = await db.scalars(
            select(LinkedInImport)
            .where(LinkedInImport.user_id == user_id)
            .order_by(LinkedInImport.created_at.desc())
            .limit(10)
        )
        return [self._map_row(r) for r in (rows_res.all() if rows_res is not None else [])]

    @staticmethod
    def _compute_diff(
        profile: object,
        normalized: NormalizedLinkedInProfileLLMOutput,
    ) -> LinkedInDiffSummary:
        existing_skills = {s.name.strip().lower() for s in getattr(profile, "skills", [])}
        new_skills = [
            sk
            for sk in normalized.skills
            if sk.strip() and sk.strip().lower() not in existing_skills
        ]
        matched_skills = len(normalized.skills) - len(new_skills)

        existing_exps = {
            (e.company.strip().lower(), e.position.strip().lower())
            for e in getattr(profile, "experiences", [])
        }
        new_exps = sum(
            1
            for e in normalized.experiences
            if (e.company.strip().lower(), e.position.strip().lower()) not in existing_exps
        )
        existing_edus = {
            (e.institution.strip().lower(), e.degree.strip().lower())
            for e in getattr(profile, "educations", [])
        }
        new_edus = sum(
            1
            for e in normalized.educations
            if (e.institution.strip().lower(), e.degree.strip().lower()) not in existing_edus
        )
        existing_certs = {c.name.strip().lower() for c in getattr(profile, "certifications", [])}
        new_certs = sum(
            1 for c in normalized.certifications if c.name.strip().lower() not in existing_certs
        )
        return LinkedInDiffSummary(
            new_skills=new_skills,
            existing_skills_matched=max(0, matched_skills),
            new_experiences_count=new_exps,
            new_educations_count=new_edus,
            new_certifications_count=new_certs,
            will_update_headline=bool(
                normalized.headline and normalized.headline != getattr(profile, "title", None)
            ),
            will_update_bio=bool(
                normalized.summary and normalized.summary != getattr(profile, "bio", None)
            ),
            will_update_location=bool(
                normalized.location and normalized.location != getattr(profile, "location", None)
            ),
        )

    @staticmethod
    def _map_row(row: LinkedInImport) -> LinkedInImportResponse:
        return LinkedInImportResponse(
            import_id=row.id,
            source_type=row.source_type,
            linkedin_url=row.linkedin_url,
            raw_char_count=row.raw_char_count,
            normalized_data=NormalizedLinkedInProfileLLMOutput.model_validate(row.normalized_data),
            diff_summary=LinkedInDiffSummary.model_validate(row.diff_summary),
            status=row.status,
            synced_at=row.synced_at,
            created_at=row.created_at,
        )
