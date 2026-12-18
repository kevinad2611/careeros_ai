import re
import unicodedata
import uuid
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.core.i18n import OutputLanguage, build_language_constraint
from app.core.storage import R2StorageClient
from app.modules.ai_gateway.schemas import AIFeature, PromptSpec
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.profile.models import Experience, UserProfile
from app.modules.profile.service import ProfileService
from app.modules.profile.taxonomy import format_taxonomy_path
from app.modules.resume.cv_builder import (
    apply_language_repairs,
    build_ats_checklist,
    build_grounded_cv_document,
    build_plain_ats_text_and_sections,
    find_mixed_language_leaks,
    render_ats_cv_docx,
    render_ats_cv_pdf,
)
from app.modules.resume.models import (
    CoverLetter,
    Resume,
    ResumeAnalysis,
    ResumeJDMatch,
    ResumeJDSuggestion,
)
from app.modules.resume.parser import validate_and_parse_resume
from app.modules.resume.schemas import (
    ATSAnalysisLLMOutput,
    CoverLetterGenerateRequest,
    CoverLetterLLMOutput,
    CoverLetterResponse,
    CoverLetterTone,
    GeneratedCVLLMOutput,
    JDMatchLLMOutput,
    JDSuggestionRecord,
    JDSuggestionSyncRequest,
    JDSuggestionSyncResponse,
    JDSyncMode,
    JDSyncSection,
    LanguageRepairLLMOutput,
    RecommendationItem,
    ResumeAnalysisResponse,
    ResumeDetailResponse,
    ResumeGenerateFromProfileResponse,
    ResumeJDMatchRequest,
    ResumeJDMatchResponse,
    ResumeListItem,
    ResumeUploadResponse,
    ScoreBreakdown,
)

BIO_MAX_LEN = 3000
EXPERIENCE_DESC_MAX_LEN = 4000
_SUMMARY_SECTION_HINTS = (
    "summary",
    "profile",
    "about",
    "objective",
    "tóm tắt",
    "giới thiệu",
    "mục tiêu",
    "tổng quan",
)
_EXPERIENCE_SECTION_HINTS = ("experience", "work", "employment", "kinh nghiệm", "công việc")


def _normalize_for_match(value: str) -> str:
    lowered = unicodedata.normalize("NFC", value).lower()
    lowered = re.sub(r"^[\s\-\u2022*–—]+", "", lowered, flags=re.MULTILINE)
    return re.sub(r"\s+", " ", lowered).strip()


def _experience_label(exp: Experience) -> str:
    return f"{exp.position} @ {exp.company}"[:320]


def _token_overlap(a: str, b: str) -> float:
    tokens_a = {t for t in re.findall(r"\w+", a) if len(t) > 2}
    tokens_b = {t for t in re.findall(r"\w+", b) if len(t) > 2}
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a)


def resolve_jd_suggestion_target(
    section: str,
    current_excerpt: str,
    experiences: list[Experience],
) -> tuple[JDSyncSection | None, uuid.UUID | None, str | None]:
    """Deterministically map a rewrite suggestion to a Profile section (zero AI cost).

    Returns (section, item_id, label). Uncertain matches return (None, None, None)
    so the user explicitly picks the destination before syncing.
    """
    norm_section = _normalize_for_match(section)
    norm_excerpt = _normalize_for_match(current_excerpt)

    # 1. Exact / substring match against an experience description
    if norm_excerpt:
        for exp in experiences:
            desc = _normalize_for_match(exp.description or "")
            if desc and (norm_excerpt in desc or (len(desc) >= 20 and desc in norm_excerpt)):
                return JDSyncSection.EXPERIENCE, exp.id, _experience_label(exp)

    # 2. Strong token overlap with a single experience (>= 60%)
    if norm_excerpt and experiences:
        scored = sorted(
            (
                (_token_overlap(norm_excerpt, _normalize_for_match(exp.description or "")), exp)
                for exp in experiences
            ),
            key=lambda pair: pair[0],
            reverse=True,
        )
        best_score, best_exp = scored[0]
        runner_up = scored[1][0] if len(scored) > 1 else 0.0
        if best_score >= 0.6 and best_score - runner_up >= 0.15:
            return JDSyncSection.EXPERIENCE, best_exp.id, _experience_label(best_exp)

    # 3. Section name hints
    if any(hint in norm_section for hint in _SUMMARY_SECTION_HINTS):
        return JDSyncSection.SUMMARY, None, None
    if any(hint in norm_section for hint in _EXPERIENCE_SECTION_HINTS) and len(experiences) == 1:
        only = experiences[0]
        return JDSyncSection.EXPERIENCE, only.id, _experience_label(only)

    return None, None, None


def apply_jd_rewrite(
    existing: str | None,
    current_excerpt: str,
    suggested_rewrite: str,
    mode: JDSyncMode,
) -> tuple[str, bool]:
    """Return (new_text, replaced_excerpt_in_place).

    - REPLACE: swap the exact excerpt in place when found; otherwise replace the whole field.
    - APPEND: add the rewrite as a new line at the end (never removes existing content).
    """
    base = (existing or "").rstrip()
    rewrite = suggested_rewrite.strip()
    if mode == JDSyncMode.APPEND:
        if not base:
            return rewrite, False
        if _normalize_for_match(rewrite) in _normalize_for_match(base):
            return base, False
        return f"{base}\n{rewrite}", False

    excerpt = current_excerpt.strip()
    if excerpt and excerpt in base:
        return base.replace(excerpt, rewrite, 1), True
    return rewrite, False


def _slugify_filename(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", ascii_name).strip("_")
    return slug[:40] or "Candidate"


def _build_strict_cv_language_rules(language: OutputLanguage) -> list[str]:
    if language == OutputLanguage.EN:
        return [
            build_language_constraint(
                language,
                domain=(
                    "CV text (headline, localized_location, professional_summary, "
                    "skill_groups categories, experiences, educations, certifications)"
                ),
            ),
            (
                "STRICT ZERO MIXED-LANGUAGE RULE (ENGLISH): Translate EVERY Vietnamese title, "
                "location (e.g. 'Tp. Hồ Chí Minh' -> 'Ho Chi Minh City, Vietnam'), company legal "
                "form ('Công ty TNHH' -> 'Co., Ltd.'), job description bullet, degree, and "
                "certification into crisp, natural ATS English. NEVER leave Vietnamese words or "
                "diacritics in any output field."
            ),
        ]
    return [
        build_language_constraint(
            language,
            domain=(
                "CV text (headline, localized_location, professional_summary, "
                "skill_groups categories, experiences, educations, certifications)"
            ),
        ),
        (
            "STRICT ZERO MIXED-LANGUAGE RULE (VIETNAMESE): Write 100% of headline, summary, "
            "skill group names, job titles, bullet points, educations, and certifications in "
            "natural, professional Vietnamese (keep only standard international technical terms, "
            "tool names, and certification acronyms such as AWS, SQL, Microsoft 365, ITIL, PMP)."
        ),
    ]


class ResumeService:
    """SF-03 AI Resume Analyzer service (Upload, Parse, ATS Analysis via AI Gateway)."""

    def __init__(
        self,
        storage_client: R2StorageClient | None = None,
        ai_gateway: AIGatewayService | None = None,
    ) -> None:
        self._storage = storage_client or R2StorageClient()
        self._ai_gateway = ai_gateway or AIGatewayService()

    async def upload_resume(
        self,
        db: AsyncSession,
        user: User,
        *,
        file_name: str,
        data: bytes,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ResumeUploadResponse:
        parsed = validate_and_parse_resume(file_name, data)

        resume_id = uuid.uuid4()
        object_key = f"resumes/{user.id}/{resume_id}.{parsed.extension}"
        file_url = self._storage.upload_bytes(
            object_key=object_key,
            data=data,
            content_type=parsed.detected_mime,
        )

        now = datetime.now(UTC)
        resume = Resume(
            id=resume_id,
            user_id=user.id,
            file_name=file_name[:255],
            file_url=file_url,
            r2_object_key=object_key,
            mime_type=parsed.detected_mime,
            file_size_bytes=len(data),
            parsed_text=parsed.extracted_text,
            parsed_sections=parsed.sections,
            parse_status="parsed",
            created_at=now,
            updated_at=now,
        )
        db.add(resume)
        await db.flush()

        await AuditService.log_event(
            db,
            action="resume.uploaded",
            resource_type="resume",
            user_id=user.id,
            resource_id=resume.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={"mime_type": parsed.detected_mime, "size_bytes": len(data)},
        )
        await db.commit()

        return ResumeUploadResponse(
            resume_id=resume.id,
            file_name=resume.file_name,
            file_url=resume.file_url,
            file_size_bytes=resume.file_size_bytes,
            mime_type=resume.mime_type,
            parse_status=resume.parse_status,
            extracted_char_count=len(parsed.extracted_text),
            created_at=now,
        )

    async def list_resumes(self, db: AsyncSession, user_id: uuid.UUID) -> list[ResumeListItem]:
        resumes = (
            await db.scalars(
                select(Resume)
                .where(Resume.user_id == user_id, Resume.deleted_at.is_(None))
                .order_by(Resume.created_at.desc())
            )
        ).all()

        items: list[ResumeListItem] = []
        for resume in resumes:
            latest_score = await db.scalar(
                select(ResumeAnalysis.ats_score)
                .where(ResumeAnalysis.resume_id == resume.id)
                .order_by(ResumeAnalysis.created_at.desc())
                .limit(1)
            )
            items.append(
                ResumeListItem(
                    resume_id=resume.id,
                    file_name=resume.file_name,
                    file_url=resume.file_url,
                    file_size_bytes=resume.file_size_bytes,
                    mime_type=resume.mime_type,
                    parse_status=resume.parse_status,
                    latest_ats_score=latest_score,
                    created_at=resume.created_at,
                )
            )
        return items

    async def get_resume_detail(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
    ) -> ResumeDetailResponse:
        resume = await db.scalar(
            select(Resume).where(
                Resume.id == resume_id,
                Resume.user_id == user_id,
                Resume.deleted_at.is_(None),
            )
        )
        if resume is None:
            raise AppException(
                code="RESUME_NOT_FOUND",
                message="Resume was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        analysis_row = await db.scalar(
            select(ResumeAnalysis)
            .where(ResumeAnalysis.resume_id == resume.id, ResumeAnalysis.user_id == user_id)
            .order_by(ResumeAnalysis.created_at.desc())
            .limit(1)
        )
        latest_analysis = (
            self._map_analysis_row(analysis_row, latency_ms=0) if analysis_row else None
        )

        return ResumeDetailResponse(
            resume_id=resume.id,
            file_name=resume.file_name,
            file_url=resume.file_url,
            file_size_bytes=resume.file_size_bytes,
            mime_type=resume.mime_type,
            parse_status=resume.parse_status,
            parsed_sections={str(k): str(v) for k, v in (resume.parsed_sections or {}).items()},
            created_at=resume.created_at,
            latest_analysis=latest_analysis,
        )

    async def analyze_resume(
        self,
        db: AsyncSession,
        user: User,
        *,
        resume_id: uuid.UUID,
        target_role: str | None = None,
        language: OutputLanguage = OutputLanguage.VI,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ResumeAnalysisResponse:
        resume = await db.scalar(
            select(Resume).where(
                Resume.id == resume_id,
                Resume.user_id == user.id,
                Resume.deleted_at.is_(None),
            )
        )
        if resume is None:
            raise AppException(
                code="RESUME_NOT_FOUND",
                message="Resume was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if not resume.parsed_text:
            raise AppException(
                code="RESUME_NOT_PARSED",
                message="Resume text is unavailable for analysis.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        group_code, sector_code, spec_code = await ProfileService.get_user_taxonomy(db, user.id)
        taxonomy_path = format_taxonomy_path(
            group_code,
            sector_code,
            spec_code,
            language=language,
        )

        prompt_spec = PromptSpec(
            role=(
                "Principal Talent Acquisition Partner and ATS Optimization Specialist across all "
                "industries (Technology & Data; Business, Marketing & Supply Chain; Engineering, "
                "Manufacturing & Construction; Healthcare, Education & Services)."
            ),
            context={
                "user_class": user.user_class,
                "career_taxonomy_path": taxonomy_path,
                "target_role": target_role or "Best-fit next role for this candidate",
                "output_language": language.value,
                "detected_sections": resume.parsed_sections,
                "resume_text": resume.parsed_text[:12000],
            },
            task=(
                "Evaluate the candidate's resume for ATS compatibility, compute an overall "
                "ATS score (0-100) with 4 component scores, write a crisp 2-4 sentence summary, "
                "extract all concrete technical/domain skills, and provide strengths, weaknesses, "
                "and actionable prioritized recommendations."
            ),
            constraints=[
                "Never invent skills, metrics, employers, or certifications not in CONTEXT.",
                "Provide at least 3 strengths, 3 weaknesses, and 3 concrete recommendations.",
                build_language_constraint(
                    language,
                    domain="resume analysis (summary, strengths, weaknesses, recommendations)",
                ),
            ],
            output_schema=ATSAnalysisLLMOutput.model_json_schema(),
            validation=[
                "ats_score and all score_breakdown values must be integers between 0 and 100.",
                "extracted_skills must contain at least 1 skill string.",
                "strengths, weaknesses, and recommendations must each contain at least 3 items.",
            ],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.RESUME_ATS_ANALYSIS,
            prompt_spec=prompt_spec,
            response_schema=ATSAnalysisLLMOutput,
        )
        output = gateway_res.data
        now = datetime.now(UTC)

        analysis = ResumeAnalysis(
            id=uuid.uuid4(),
            resume_id=resume.id,
            user_id=user.id,
            target_role=target_role,
            ats_score=output.ats_score,
            score_breakdown=output.score_breakdown.model_dump(mode="json"),
            summary=output.summary,
            extracted_skills=output.extracted_skills,
            strengths=output.strengths,
            weaknesses=output.weaknesses,
            recommendations=[r.model_dump(mode="json") for r in output.recommendations],
            model_used=gateway_res.model,
            created_at=now,
        )
        db.add(analysis)
        await db.flush()

        await AuditService.log_event(
            db,
            action="resume.analyzed",
            resource_type="resume_analysis",
            user_id=user.id,
            resource_id=analysis.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={"ats_score": output.ats_score, "model_used": gateway_res.model},
        )
        await db.commit()

        return self._map_analysis_row(analysis, latency_ms=gateway_res.latency_ms)

    async def generate_from_profile(
        self,
        db: AsyncSession,
        user: User,
        *,
        target_role: str | None = None,
        language: OutputLanguage = OutputLanguage.VI,
        include_avatar: bool = False,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ResumeGenerateFromProfileResponse:
        profile = await ProfileService.get_full_profile(db, user)

        has_career_facts = bool(
            profile.experiences
            or profile.educations
            or profile.skills
            or (profile.bio and profile.bio.strip())
        )
        if not has_career_facts:
            raise AppException(
                code="PROFILE_DATA_INSUFFICIENT",
                message=(
                    "Please add at least your bio, skills, experience, or education in "
                    "User Profile before generating an ATS CV. CareerOS AI never fabricates data."
                ),
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        taxonomy_path = format_taxonomy_path(
            profile.industry_group_code,
            profile.industry_sector_code,
            profile.specialization_code,
            language=language,
        )
        effective_target = (
            (target_role or "").strip()
            or (profile.target_role or "").strip()
            or (profile.title or "").strip()
            or (profile.current_role or "").strip()
            or "Professional"
        )

        indexed_skills = [
            {"source_index": idx, "name": s.name} for idx, s in enumerate(profile.skills)
        ]
        indexed_experiences = [
            {
                "source_index": idx,
                "position": exp.position,
                "company": exp.company,
                "start_date": str(exp.start_date),
                "end_date": str(exp.end_date) if exp.end_date else None,
                "is_current": exp.is_current,
                "description": exp.description,
            }
            for idx, exp in enumerate(profile.experiences)
        ]
        indexed_educations = [
            {
                "source_index": idx,
                "institution": edu.institution,
                "degree": edu.degree,
                "field_of_study": edu.field_of_study,
                "start_year": edu.start_year,
                "end_year": edu.end_year,
            }
            for idx, edu in enumerate(profile.educations)
        ]
        indexed_certifications = [
            {
                "source_index": idx,
                "name": cert.name,
                "issuer": cert.issuer,
                "issue_date": str(cert.issue_date) if cert.issue_date else None,
            }
            for idx, cert in enumerate(profile.certifications)
        ]

        prompt_spec = PromptSpec(
            role=(
                "Certified Professional Resume Writer (CPRW) and Strict ATS Compliance Specialist "
                "across all industries."
            ),
            context={
                "output_language": language.value,
                "career_taxonomy_path": taxonomy_path,
                "target_role": effective_target,
                "full_name": profile.full_name,
                "title": profile.title,
                "current_role": profile.current_role,
                "location": profile.location,
                "bio": profile.bio,
                "skills": indexed_skills,
                "experiences": indexed_experiences,
                "educations": indexed_educations,
                "certifications": indexed_certifications,
            },
            task=(
                "Transform ONLY the candidate's real profile data in CONTEXT into a strict "
                "ATS-compliant resume JSON: concise target-aligned headline, localized_location "
                "(null if CONTEXT.location is empty), 2-4 sentence professional_summary, "
                "skill_groups grouping ONLY CONTEXT.skills (each item referencing exact "
                "source_index with localized_name translated strictly into output_language), "
                "experiences (referencing each exact source_index with action-verb bullets "
                "rewritten strictly from description), educations (referencing each exact "
                "source_index), and certifications (referencing each exact source_index)."
            ),
            constraints=[
                (
                    "ABSOLUTE ZERO-HALLUCINATION RULE: NEVER invent employers, job titles, "
                    "projects, degrees, certifications, skills, percentages, revenue numbers, "
                    "headcounts, or metrics that do not exist in CONTEXT."
                ),
                (
                    "For skill_groups, emit ONLY source_index values from CONTEXT.skills and "
                    "translate every Vietnamese skill name into natural English when "
                    "output_language='en' (e.g. 'Đám mây & Định danh' -> 'Cloud & Identity', "
                    "'Phân tích dữ liệu' -> 'Data Analytics', 'Hệ thống Sản xuất OT' -> "
                    "'OT Manufacturing Systems') or natural Vietnamese when output_language='vi' "
                    "(preserving only standard product/tool acronyms like Microsoft 365, SQL, AWS)."
                ),
                (
                    "For experiences, educations, and certifications, emit ONLY source_index "
                    "values present in CONTEXT and preserve every factual record without "
                    "fabricating new entries."
                ),
                (
                    "If CONTEXT.experiences, CONTEXT.educations, CONTEXT.certifications, or "
                    "CONTEXT.skills is empty, return an empty list for that field."
                ),
                "Start each experience bullet with a strong action verb in concise ATS style.",
                *_build_strict_cv_language_rules(language),
            ],
            output_schema=GeneratedCVLLMOutput.model_json_schema(),
            validation=[
                (
                    "professional_summary must be 2-4 crisp ATS sentences grounded strictly "
                    "in CONTEXT."
                ),
                "Every source_index must exist in CONTEXT; never add fabricated records.",
                (
                    "Every skill item must reference a valid source_index from CONTEXT.skills "
                    "and have localized_name strictly in output_language."
                ),
                (
                    "All output text must strictly match output_language with zero "
                    "mixed-language text."
                ),
            ],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.CV_REWRITE,
            prompt_spec=prompt_spec,
            response_schema=GeneratedCVLLMOutput,
        )

        doc, grounding, checklist = build_grounded_cv_document(
            profile=profile,
            email=user.email,
            llm_output=gateway_res.data,
            language=language,
            taxonomy_path=taxonomy_path,
        )

        # Zero Mixed-Language Repair Gate: auto-translate any residual mixed-language fields
        leaks = find_mixed_language_leaks(doc, language)
        if leaks:
            translations: dict[str, str] = {}
            try:
                repair_spec = PromptSpec(
                    role="Bilingual ATS Resume Translator ensuring 100% single-language purity.",
                    context={"target_language": language.value, "fields_to_translate": leaks},
                    task=(
                        "Translate every value in fields_to_translate strictly into "
                        "target_language while preserving exact factual meaning and standard "
                        "technical product names/acronyms. Return JSON mapping each exact key "
                        "to its translated string."
                    ),
                    constraints=[
                        "Never add new facts, numbers, employers, or skills.",
                        *_build_strict_cv_language_rules(language),
                    ],
                    output_schema=LanguageRepairLLMOutput.model_json_schema(),
                    validation=[
                        "Every key from fields_to_translate must appear in translations.",
                        "Every translated value must strictly match target_language.",
                    ],
                )
                repair_res = await self._ai_gateway.execute(
                    db,
                    user_id=user.id,
                    feature=AIFeature.CV_REWRITE,
                    prompt_spec=repair_spec,
                    response_schema=LanguageRepairLLMOutput,
                    billable=False,
                )
                translations = repair_res.data.translations
            except Exception:
                translations = {}

            doc, repaired_keys = apply_language_repairs(doc, translations, language)
            remaining_leaks = find_mixed_language_leaks(doc, language)
            grounding = grounding.model_copy(
                update={
                    "language_purity_passed": len(remaining_leaks) == 0,
                    "repaired_mixed_language_fields": repaired_keys,
                }
            )
            checklist = build_ats_checklist(
                verified_facts_count=grounding.verified_facts_count,
                language=language,
                language_purity_passed=grounding.language_purity_passed,
            )

        avatar_bytes: bytes | None = None
        if include_avatar and profile.avatar_url:
            avatar_key = await ProfileService.get_avatar_object_key(db, user.id)
            if isinstance(avatar_key, str) and avatar_key:
                avatar_bytes = self._storage.download_bytes(avatar_key)

        pdf_bytes = render_ats_cv_pdf(doc, language=language, avatar_bytes=avatar_bytes)
        docx_bytes = render_ats_cv_docx(doc, language=language, avatar_bytes=avatar_bytes)
        plain_text, sections = build_plain_ats_text_and_sections(doc, language)

        resume_id = uuid.uuid4()
        ts_prefix = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y%m%d_%H%M")
        base_name = (
            f"{ts_prefix}_CV_ATS_{_slugify_filename(profile.full_name)}_{language.value.upper()}"
        )
        pdf_file_name = f"{base_name}.pdf"
        pdf_key = f"resumes/{user.id}/{resume_id}.pdf"
        docx_key = f"resumes/{user.id}/{resume_id}.docx"

        pdf_url = self._storage.upload_bytes(
            object_key=pdf_key,
            data=pdf_bytes,
            content_type="application/pdf",
        )
        docx_url = self._storage.upload_bytes(
            object_key=docx_key,
            data=docx_bytes,
            content_type=(
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            ),
        )

        now = datetime.now(UTC)
        resume = Resume(
            id=resume_id,
            user_id=user.id,
            file_name=pdf_file_name[:255],
            file_url=pdf_url,
            r2_object_key=pdf_key,
            mime_type="application/pdf",
            file_size_bytes=len(pdf_bytes),
            parsed_text=plain_text,
            parsed_sections=sections,
            parse_status="parsed",
            created_at=now,
            updated_at=now,
        )
        db.add(resume)
        await db.flush()

        await AuditService.log_event(
            db,
            action="resume.generated_from_profile",
            resource_type="resume",
            user_id=user.id,
            resource_id=resume.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "language": language.value,
                "include_avatar": include_avatar,
                "verified_facts_count": grounding.verified_facts_count,
                "filtered_unverified_skills": len(grounding.filtered_unverified_skills),
                "unverified_numbers_detected": len(grounding.unverified_numbers_detected),
                "model_used": gateway_res.model,
            },
        )
        await db.commit()

        return ResumeGenerateFromProfileResponse(
            resume_id=resume.id,
            file_name=pdf_file_name,
            pdf_url=pdf_url,
            docx_url=docx_url,
            language=language,
            include_avatar=include_avatar,
            cv_document=doc,
            ats_checklist=checklist,
            grounding_report=grounding,
            model_used=gateway_res.model,
            latency_ms=gateway_res.latency_ms,
            created_at=now,
        )

    async def match_resume_with_jd(
        self,
        db: AsyncSession,
        user: User,
        payload: ResumeJDMatchRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ResumeJDMatchResponse:
        resume = await db.scalar(
            select(Resume).where(
                Resume.id == payload.resume_id,
                Resume.user_id == user.id,
                Resume.deleted_at.is_(None),
            )
        )
        if resume is None:
            raise AppException(
                code="RESUME_NOT_FOUND",
                message="Resume was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if not resume.parsed_text:
            raise AppException(
                code="RESUME_NOT_PARSED",
                message="Resume text is unavailable for JD matching.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        group_code, sector_code, spec_code = await ProfileService.get_user_taxonomy(db, user.id)
        taxonomy_path = format_taxonomy_path(
            group_code,
            sector_code,
            spec_code,
            language=payload.language,
        )

        prompt_spec = PromptSpec(
            role=(
                "Senior Executive Recruiter and ATS Keyword Alignment Specialist across all "
                "industries."
            ),
            context={
                "output_language": payload.language.value,
                "career_taxonomy_path": taxonomy_path,
                "resume_file_name": resume.file_name,
                "job_title": payload.job_title or "Target Role from JD",
                "job_description": payload.job_description[:10000],
                "resume_text": resume.parsed_text[:10000],
            },
            task=(
                "Compare the candidate's actual resume_text against the provided job_description. "
                "Compute a realistic match_score (0-100%), write a crisp executive summary, list "
                "concrete matched_keywords found in the CV, list missing_keywords required by the "
                "JD, and provide 2-6 targeted rewrite_suggestions showing exact current_excerpt "
                "from the CV and suggested_rewrite improving keyword alignment."
            ),
            constraints=[
                (
                    "ABSOLUTE ZERO-HALLUCINATION RULE: In suggested_rewrite, ONLY rephrase and "
                    "sharpen real accomplishments already present in resume_text. NEVER invent "
                    "experience, employers, certifications, or fake metrics that the candidate "
                    "does not have."
                ),
                (
                    "Each current_excerpt must quote or closely reflect a real section from "
                    "resume_text."
                ),
                build_language_constraint(
                    payload.language,
                    domain=(
                        "JD match analysis (summary, section labels, suggested_rewrite, reason)"
                    ),
                ),
            ],
            output_schema=JDMatchLLMOutput.model_json_schema(),
            validation=[
                "match_score must be an integer between 0 and 100.",
                "rewrite_suggestions must contain at least 2 concrete, grounded items.",
            ],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.RESUME_JD_MATCH,
            prompt_spec=prompt_spec,
            response_schema=JDMatchLLMOutput,
        )
        out = gateway_res.data

        await AuditService.log_event(
            db,
            action="resume.jd_matched",
            resource_type="resume",
            user_id=user.id,
            resource_id=resume.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "match_score": out.match_score,
                "job_title": payload.job_title,
                "language": payload.language.value,
                "model_used": gateway_res.model,
            },
        )
        experiences = list(
            (
                await db.scalars(
                    select(Experience)
                    .where(Experience.user_id == user.id)
                    .order_by(Experience.sort_order)
                )
            ).all()
        )

        match_row = ResumeJDMatch(
            id=uuid.uuid4(),
            user_id=user.id,
            resume_id=resume.id,
            job_title=payload.job_title,
            job_description=payload.job_description,
            language=payload.language.value,
            match_score=out.match_score,
            summary=out.summary,
            matched_keywords=list(out.matched_keywords),
            missing_keywords=list(out.missing_keywords),
            model_used=gateway_res.model,
            latency_ms=gateway_res.latency_ms,
        )
        db.add(match_row)
        await db.flush()

        suggestion_rows: list[ResumeJDSuggestion] = []
        for idx, item in enumerate(out.rewrite_suggestions):
            target_section, target_item_id, target_label = resolve_jd_suggestion_target(
                item.section, item.current_excerpt, experiences
            )
            row = ResumeJDSuggestion(
                id=uuid.uuid4(),
                match_id=match_row.id,
                user_id=user.id,
                sort_order=idx,
                section=item.section,
                current_excerpt=item.current_excerpt,
                suggested_rewrite=item.suggested_rewrite,
                reason=item.reason,
                target_profile_section=target_section.value if target_section else None,
                target_item_id=target_item_id,
                target_label=target_label,
                sync_status="unsynced",
            )
            db.add(row)
            suggestion_rows.append(row)

        await db.commit()

        return self._map_jd_match(
            match_row,
            suggestion_rows,
            file_name=resume.file_name,
            created_at=datetime.now(UTC),
        )

    # ------------------------------------------------------------------
    # Persisted JD match history & Profile sync (P8.13)
    # ------------------------------------------------------------------

    @staticmethod
    def _map_suggestion(row: ResumeJDSuggestion) -> JDSuggestionRecord:
        section = row.target_profile_section
        mode = row.sync_mode
        return JDSuggestionRecord(
            id=row.id,
            section=row.section,
            current_excerpt=row.current_excerpt,
            suggested_rewrite=row.suggested_rewrite,
            reason=row.reason,
            target_profile_section=JDSyncSection(section) if section else None,
            target_item_id=row.target_item_id,
            target_label=row.target_label,
            sync_status=row.sync_status,
            sync_mode=JDSyncMode(mode) if mode else None,
            synced_at=row.synced_at,
        )

    def _map_jd_match(
        self,
        row: ResumeJDMatch,
        suggestions: list[ResumeJDSuggestion],
        *,
        file_name: str,
        created_at: datetime | None = None,
    ) -> ResumeJDMatchResponse:
        return ResumeJDMatchResponse(
            match_id=row.id,
            resume_id=row.resume_id,
            file_name=file_name,
            job_title=row.job_title,
            job_description=row.job_description,
            match_score=row.match_score,
            summary=row.summary,
            matched_keywords=[str(k) for k in row.matched_keywords or []],
            missing_keywords=[str(k) for k in row.missing_keywords or []],
            rewrite_suggestions=[
                self._map_suggestion(s) for s in sorted(suggestions, key=lambda s: s.sort_order)
            ],
            language=OutputLanguage(row.language if row.language in ("vi", "en") else "vi"),
            model_used=row.model_used,
            latency_ms=row.latency_ms,
            created_at=row.created_at or created_at or datetime.now(UTC),
        )

    async def _get_owned_resume(
        self, db: AsyncSession, user_id: uuid.UUID, resume_id: uuid.UUID
    ) -> Resume:
        resume = await db.scalar(
            select(Resume).where(
                Resume.id == resume_id,
                Resume.user_id == user_id,
                Resume.deleted_at.is_(None),
            )
        )
        if resume is None:
            raise AppException(
                code="RESUME_NOT_FOUND",
                message="Resume was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return resume

    async def _load_suggestions(
        self, db: AsyncSession, match_ids: list[uuid.UUID]
    ) -> dict[uuid.UUID, list[ResumeJDSuggestion]]:
        grouped: dict[uuid.UUID, list[ResumeJDSuggestion]] = {mid: [] for mid in match_ids}
        if not match_ids:
            return grouped
        rows = (
            await db.scalars(
                select(ResumeJDSuggestion)
                .where(
                    ResumeJDSuggestion.match_id.in_(match_ids),
                    ResumeJDSuggestion.deleted_at.is_(None),
                )
                .order_by(ResumeJDSuggestion.sort_order)
            )
        ).all()
        for row in rows:
            grouped.setdefault(row.match_id, []).append(row)
        return grouped

    async def list_jd_matches(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        *,
        limit: int = 20,
    ) -> list[ResumeJDMatchResponse]:
        resume = await self._get_owned_resume(db, user_id, resume_id)
        matches = list(
            (
                await db.scalars(
                    select(ResumeJDMatch)
                    .where(
                        ResumeJDMatch.resume_id == resume.id,
                        ResumeJDMatch.user_id == user_id,
                        ResumeJDMatch.deleted_at.is_(None),
                    )
                    .order_by(ResumeJDMatch.created_at.desc())
                    .limit(limit)
                )
            ).all()
        )
        grouped = await self._load_suggestions(db, [m.id for m in matches])
        return [
            self._map_jd_match(m, grouped.get(m.id, []), file_name=resume.file_name)
            for m in matches
        ]

    async def _get_owned_match(
        self, db: AsyncSession, user_id: uuid.UUID, match_id: uuid.UUID
    ) -> ResumeJDMatch:
        match_row = await db.scalar(
            select(ResumeJDMatch).where(
                ResumeJDMatch.id == match_id,
                ResumeJDMatch.user_id == user_id,
                ResumeJDMatch.deleted_at.is_(None),
            )
        )
        if match_row is None:
            raise AppException(
                code="JD_MATCH_NOT_FOUND",
                message="JD match result was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return match_row

    async def get_jd_match(
        self, db: AsyncSession, user_id: uuid.UUID, match_id: uuid.UUID
    ) -> ResumeJDMatchResponse:
        match_row = await self._get_owned_match(db, user_id, match_id)
        resume = await self._get_owned_resume(db, user_id, match_row.resume_id)
        grouped = await self._load_suggestions(db, [match_row.id])
        return self._map_jd_match(
            match_row, grouped.get(match_row.id, []), file_name=resume.file_name
        )

    async def sync_jd_suggestion(
        self,
        db: AsyncSession,
        user: User,
        match_id: uuid.UUID,
        suggestion_id: uuid.UUID,
        payload: JDSuggestionSyncRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> JDSuggestionSyncResponse:
        match_row = await self._get_owned_match(db, user.id, match_id)
        suggestion = await db.scalar(
            select(ResumeJDSuggestion).where(
                ResumeJDSuggestion.id == suggestion_id,
                ResumeJDSuggestion.match_id == match_row.id,
                ResumeJDSuggestion.user_id == user.id,
                ResumeJDSuggestion.deleted_at.is_(None),
            )
        )
        if suggestion is None:
            raise AppException(
                code="JD_SUGGESTION_NOT_FOUND",
                message="Rewrite suggestion was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        replaced_in_place = False
        if payload.target_section == JDSyncSection.SUMMARY:
            profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
            if profile is None:
                profile = await ProfileService.initialize_empty_profile(db, user.id)
            new_text, replaced_in_place = apply_jd_rewrite(
                profile.bio,
                suggestion.current_excerpt,
                suggestion.suggested_rewrite,
                payload.mode,
            )
            if len(new_text) > BIO_MAX_LEN:
                raise AppException(
                    code="PROFILE_FIELD_TOO_LONG",
                    message=(
                        f"Professional summary would exceed {BIO_MAX_LEN} characters. "
                        "Use Replace mode or shorten the summary first."
                    ),
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                )
            profile.bio = new_text
            target_label = "summary"
            target_item_id: uuid.UUID | None = None
        else:
            if payload.target_item_id is None:
                raise AppException(
                    code="JD_SYNC_TARGET_REQUIRED",
                    message="Please choose which work experience to update.",
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                )
            experience = await db.scalar(
                select(Experience).where(
                    Experience.id == payload.target_item_id,
                    Experience.user_id == user.id,
                )
            )
            if experience is None:
                raise AppException(
                    code="EXPERIENCE_NOT_FOUND",
                    message="Selected work experience was not found in your Profile.",
                    status_code=status.HTTP_404_NOT_FOUND,
                )
            new_text, replaced_in_place = apply_jd_rewrite(
                experience.description,
                suggestion.current_excerpt,
                suggestion.suggested_rewrite,
                payload.mode,
            )
            if len(new_text) > EXPERIENCE_DESC_MAX_LEN:
                raise AppException(
                    code="PROFILE_FIELD_TOO_LONG",
                    message=(
                        f"Experience description would exceed {EXPERIENCE_DESC_MAX_LEN} "
                        "characters. Use Replace mode or shorten it first."
                    ),
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                )
            experience.description = new_text
            target_label = _experience_label(experience)
            target_item_id = experience.id

        now = datetime.now(UTC)
        suggestion.target_profile_section = payload.target_section.value
        suggestion.target_item_id = target_item_id
        suggestion.target_label = target_label
        suggestion.sync_status = "synced"
        suggestion.sync_mode = payload.mode.value
        suggestion.synced_at = now

        await AuditService.log_event(
            db,
            action="resume.jd_suggestion_synced",
            resource_type="resume_jd_suggestion",
            user_id=user.id,
            resource_id=suggestion.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "match_id": str(match_row.id),
                "target_section": payload.target_section.value,
                "target_item_id": str(target_item_id) if target_item_id else None,
                "mode": payload.mode.value,
                "replaced_excerpt": replaced_in_place,
            },
        )
        await db.commit()

        return JDSuggestionSyncResponse(
            suggestion=self._map_suggestion(suggestion),
            target_section=payload.target_section,
            target_label=target_label,
            mode=payload.mode,
            replaced_excerpt=replaced_in_place,
        )

    async def generate_cover_letter(
        self,
        db: AsyncSession,
        user: User,
        payload: CoverLetterGenerateRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> CoverLetterResponse:
        profile = await ProfileService.get_full_profile(db, user)
        resume_excerpt = ""
        if payload.resume_id is not None:
            resume_row = await db.scalar(
                select(Resume).where(
                    Resume.id == payload.resume_id,
                    Resume.user_id == user.id,
                    Resume.deleted_at.is_(None),
                )
            )
            if resume_row is not None and resume_row.raw_text:
                resume_excerpt = resume_row.raw_text[:4500]

        prompt_spec = PromptSpec(
            role=(
                "Executive Career Writer crafting tailored, high-impact Cover Letters "
                "strictly grounded in verified candidate data with zero hallucination."
            ),
            context={
                "candidate_name": profile.full_name,
                "candidate_email": user.email,
                "candidate_title": profile.title or profile.current_role,
                "candidate_skills": [s.name for s in profile.skills][:25],
                "candidate_experiences": [
                    {
                        "position": e.position,
                        "company": e.company,
                        "description": e.description,
                    }
                    for e in profile.experiences[:5]
                ],
                "candidate_certifications": [c.name for c in profile.certifications][:8],
                "resume_excerpt": resume_excerpt,
                "company_name": payload.company_name,
                "job_title": payload.job_title,
                "job_description": payload.job_description[:6000],
                "tone": payload.tone.value,
                "output_language": payload.language.value,
            },
            task=(
                "Write a tailored, persuasive Cover Letter for company_name and job_title in "
                "clean Markdown (greeting, opening hook, 2 body paragraphs connecting real "
                "achievements to job_description requirements, and confident closing). Return "
                "subject_line, content_markdown, and 3 key_highlights."
            ),
            constraints=[
                "ZERO HALLUCINATION: Use ONLY real experiences, skills, and metrics from context.",
                "Never invent employers, years of experience, or unverified numbers.",
                build_language_constraint(
                    payload.language,
                    domain="cover letter subject_line, content_markdown, and key_highlights",
                ),
            ],
            output_schema=CoverLetterLLMOutput.model_json_schema(),
            validation=[
                "content_markdown must be 220-450 words, well-structured, and ready to send.",
                "All output text must strictly match output_language with zero mixed-language.",
            ],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.COVER_LETTER,
            prompt_spec=prompt_spec,
            response_schema=CoverLetterLLMOutput,
            billable=True,
        )
        out = gateway_res.data
        now = datetime.now(UTC)

        row = CoverLetter(
            id=uuid.uuid4(),
            user_id=user.id,
            resume_id=payload.resume_id,
            company_name=payload.company_name.strip(),
            job_title=payload.job_title.strip(),
            tone=payload.tone.value,
            language=payload.language.value,
            subject_line=out.subject_line,
            content_markdown=out.content_markdown,
            key_highlights=out.key_highlights,
            model_used=gateway_res.model,
            created_at=now,
        )
        db.add(row)
        await db.flush()

        await AuditService.log_event(
            db,
            action="resume.cover_letter_generated",
            resource_type="cover_letter",
            user_id=user.id,
            resource_id=row.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={"company_name": row.company_name, "job_title": row.job_title},
        )
        await db.commit()
        return CoverLetterResponse(
            cover_letter_id=row.id,
            resume_id=row.resume_id,
            company_name=row.company_name,
            job_title=row.job_title,
            tone=CoverLetterTone(row.tone),
            language=OutputLanguage(row.language if row.language in ("vi", "en") else "vi"),
            subject_line=row.subject_line,
            content_markdown=row.content_markdown,
            key_highlights=list(row.key_highlights or []),
            model_used=row.model_used,
            created_at=row.created_at,
        )

    async def list_cover_letters(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> list[CoverLetterResponse]:
        rows_res = await db.scalars(
            select(CoverLetter)
            .where(CoverLetter.user_id == user_id)
            .order_by(CoverLetter.created_at.desc())
            .limit(15)
        )
        rows = list(rows_res.all() if rows_res is not None else [])
        return [
            CoverLetterResponse(
                cover_letter_id=r.id,
                resume_id=r.resume_id,
                company_name=r.company_name,
                job_title=r.job_title,
                tone=CoverLetterTone(r.tone),
                language=OutputLanguage(r.language if r.language in ("vi", "en") else "vi"),
                subject_line=r.subject_line,
                content_markdown=r.content_markdown,
                key_highlights=list(r.key_highlights or []),
                model_used=r.model_used,
                created_at=r.created_at,
            )
            for r in rows
        ]

    @staticmethod
    def _map_analysis_row(
        row: ResumeAnalysis,
        *,
        latency_ms: int,
    ) -> ResumeAnalysisResponse:
        return ResumeAnalysisResponse(
            analysis_id=row.id,
            resume_id=row.resume_id,
            target_role=row.target_role,
            ats_score=row.ats_score,
            score_breakdown=ScoreBreakdown.model_validate(row.score_breakdown),
            summary=row.summary,
            extracted_skills=[str(s) for s in row.extracted_skills],
            strengths=[str(s) for s in row.strengths],
            weaknesses=[str(w) for w in row.weaknesses],
            recommendations=[
                RecommendationItem.model_validate(item) for item in row.recommendations
            ],
            model_used=row.model_used,
            latency_ms=latency_ms,
            created_at=row.created_at,
        )
