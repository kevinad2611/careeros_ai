import socket
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Literal
from urllib.parse import urlparse

from fastapi import status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.metrics import TRANSLATION_JOB_FAILED_TOTAL
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.i18n.models import LocalizedContent, TranslationJob
from app.modules.i18n.schemas import (
    LocaleCode,
    LocalePreferencesRequest,
    LocalePreferencesResponse,
    LocalizedFieldResponse,
    SaveSourceContentRequest,
    SaveSourceContentResponse,
    TranslationJobResponse,
    UpdateTranslationReviewRequest,
)
from app.modules.i18n.validator import TranslationValidator
from app.modules.profile.models import UserProfile

TranslatorFn = Callable[[str, list[str]], Awaitable[str]]


class _AITranslationPayload(BaseModel):
    translated_en: str = Field(min_length=1)


async def _default_ai_translator(source_vi: str, protected_terms: list[str]) -> str:
    gateway = AIGatewayService()
    terms_hint = ", ".join(protected_terms) if protected_terms else "none"
    res = await gateway.generate_structured(
        task="bilingual_translation_vi_en",
        role=(
            "You are a professional Vietnamese-to-English localization specialist "
            "for CareerOS AI."
        ),
        context=(
            f"Source Vietnamese text:\n{source_vi}\n\n"
            f"Protected proper nouns/terms to keep verbatim: {terms_hint}"
        ),
        task_prompt=(
            "Translate the Vietnamese text into natural, accurate professional English. "
            "Do NOT translate UUIDs, emails, URLs, numbers/currency amounts, certification codes, "
            "taxonomy codes, transaction codes, or proper nouns."
        ),
        constraints=[
            "Return ONLY valid JSON matching the schema.",
            "Preserve all UUIDs, emails, URLs, numeric figures, codes, and proper nouns verbatim.",
            "Output must contain zero untranslated Vietnamese words outside proper nouns.",
        ],
        output_model=_AITranslationPayload,
        user_id=None,
        db=None,
    )
    return res.data.translated_en


def _dispatch_translation_job_async(
    job_id: uuid.UUID,
    protected_terms: list[str] | None,
) -> None:
    """Best-effort non-blocking Celery enqueue with fast TCP broker probe."""
    try:
        parsed = urlparse(get_settings().redis_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 6379
        with socket.create_connection((host, port), timeout=0.15):
            pass
        from app.modules.i18n.tasks import translate_content_job_task

        translate_content_job_task.apply_async(
            args=[str(job_id), protected_terms],
            retry=False,
        )
    except Exception:
        # Non-blocking: Vietnamese source is already persisted; worker can pick up later
        pass


class BilingualContentService:
    """Manages vi source-of-truth storage, async vi->en jobs, versioning & validation."""

    @staticmethod
    def _map_job(job: TranslationJob) -> TranslationJobResponse:
        return TranslationJobResponse(
            id=job.id,
            entity_type=job.entity_type,
            entity_id=job.entity_id,
            field_name=job.field_name,
            source_locale=job.source_locale,
            target_locale=job.target_locale,
            source_version=int(job.source_version),
            status=job.status,
            attempts=int(job.attempts),
            max_attempts=int(job.max_attempts),
            error_code=job.error_code,
            error_message=job.error_message,
            is_sensitive=bool(job.is_sensitive),
            completed_at=job.completed_at,
            created_at=job.created_at,
        )

    @staticmethod
    async def get_locale_preferences(
        db: AsyncSession,
        *,
        user: User,
    ) -> LocalePreferencesResponse:
        profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
        if profile is None:
            return LocalePreferencesResponse(
                preferred_locale="vi",
                bilingual_auto_translate_consent=False,
            )
        locale_val: LocaleCode = "en" if profile.preferred_locale == "en" else "vi"
        return LocalePreferencesResponse(
            preferred_locale=locale_val,
            bilingual_auto_translate_consent=bool(profile.bilingual_auto_translate_consent),
        )

    @staticmethod
    async def update_locale_preferences(
        db: AsyncSession,
        *,
        user: User,
        req: LocalePreferencesRequest,
    ) -> LocalePreferencesResponse:
        profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
        now = datetime.now(UTC)
        prev_consent: bool | None = None
        if profile is None:
            profile = UserProfile(
                id=uuid.uuid4(),
                user_id=user.id,
                preferred_locale=req.preferred_locale,
                bilingual_auto_translate_consent=bool(req.bilingual_auto_translate_consent),
                created_at=now,
                updated_at=now,
            )
            db.add(profile)
            await db.flush()
        else:
            prev_consent = bool(profile.bilingual_auto_translate_consent)
            profile.preferred_locale = req.preferred_locale
            if req.bilingual_auto_translate_consent is not None:
                profile.bilingual_auto_translate_consent = bool(
                    req.bilingual_auto_translate_consent
                )
            profile.updated_at = now

        if (
            req.bilingual_auto_translate_consent is not None
            and prev_consent != bool(req.bilingual_auto_translate_consent)
        ):
            await AuditService.log_event(
                db,
                action="i18n.consent.updated",
                resource_type="user_profile",
                user_id=user.id,
                resource_id=profile.id,
                metadata={
                    "previous_consent": prev_consent,
                    "new_consent": bool(req.bilingual_auto_translate_consent),
                    "preferred_locale": profile.preferred_locale,
                },
            )
        await db.commit()
        locale_val: LocaleCode = "en" if profile.preferred_locale == "en" else "vi"
        return LocalePreferencesResponse(
            preferred_locale=locale_val,
            bilingual_auto_translate_consent=bool(profile.bilingual_auto_translate_consent),
        )

    @staticmethod
    async def save_vietnamese_source(
        db: AsyncSession,
        *,
        user: User,
        req: SaveSourceContentRequest,
    ) -> SaveSourceContentResponse:
        """Persist Vietnamese source immediately, stale existing EN, and enqueue EN job."""
        now = datetime.now(UTC)
        vi_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == req.entity_type,
                LocalizedContent.entity_id == req.entity_id,
                LocalizedContent.field_name == req.field_name,
                LocalizedContent.locale == "vi",
            )
        )
        if vi_row is None:
            new_version = 1
            vi_row = LocalizedContent(
                id=uuid.uuid4(),
                entity_type=req.entity_type,
                entity_id=req.entity_id,
                field_name=req.field_name,
                locale="vi",
                value=req.value_vi.strip(),
                source_version=new_version,
                translation_status="ready",
                created_at=now,
                updated_at=now,
            )
            db.add(vi_row)
        else:
            new_version = int(vi_row.source_version) + 1
            vi_row.value = req.value_vi.strip()
            vi_row.source_version = new_version
            vi_row.translation_status = "ready"
            vi_row.updated_at = now

        # CR-CP-002 (d): Mark any previous EN translation as stale immediately
        en_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == req.entity_type,
                LocalizedContent.entity_id == req.entity_id,
                LocalizedContent.field_name == req.field_name,
                LocalizedContent.locale == "en",
            )
        )
        if en_row is not None:
            en_row.translation_status = "stale"
            en_row.updated_at = now

        # Consent check for sensitive data (CV, salary, personal answers)
        consent_granted = True
        if req.is_sensitive:
            profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
            consent_granted = bool(profile and profile.bilingual_auto_translate_consent)

        job = TranslationJob(
            id=uuid.uuid4(),
            entity_type=req.entity_type,
            entity_id=req.entity_id,
            field_name=req.field_name,
            source_locale="vi",
            target_locale="en",
            source_version=new_version,
            status="pending" if consent_granted else "needs_review",
            attempts=0,
            max_attempts=3,
            error_code=None if consent_granted else "CONSENT_REQUIRED",
            error_message=(
                None
                if consent_granted
                else "Sensitive content requires bilingual_auto_translate_consent=true."
            ),
            is_sensitive=req.is_sensitive,
            requested_by=user.id,
            created_at=now,
            updated_at=now,
        )
        db.add(job)
        await db.commit()

        if job.status == "pending":
            _dispatch_translation_job_async(job.id, req.protected_terms)

        source_resp = LocalizedFieldResponse(
            entity_type=vi_row.entity_type,
            entity_id=vi_row.entity_id,
            field_name=vi_row.field_name,
            requested_locale="vi",
            resolved_locale="vi",
            value=vi_row.value,
            source_version=new_version,
            translation_status="ready",
            updated_at=vi_row.updated_at,
        )
        return SaveSourceContentResponse(
            source_content=source_resp,
            translation_job=BilingualContentService._map_job(job),
        )

    @staticmethod
    async def process_translation_job(
        db: AsyncSession,
        *,
        job_id: uuid.UUID,
        protected_terms: list[str] | None = None,
        translator: TranslatorFn | None = None,
    ) -> TranslationJobResponse:
        """Execute a vi->en translation job with validation, retry tracking, and audit."""
        job = await db.scalar(select(TranslationJob).where(TranslationJob.id == job_id))
        if job is None:
            raise AppException(
                code="TRANSLATION_JOB_NOT_FOUND",
                message="Translation job not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if job.status == "needs_review" and job.error_code == "CONSENT_REQUIRED":
            return BilingualContentService._map_job(job)

        vi_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == job.entity_type,
                LocalizedContent.entity_id == job.entity_id,
                LocalizedContent.field_name == job.field_name,
                LocalizedContent.locale == "vi",
            )
        )
        now = datetime.now(UTC)
        if vi_row is None:
            job.status = "failed"
            job.error_code = "SOURCE_NOT_FOUND"
            job.error_message = "Original Vietnamese source content was not found."
            job.updated_at = now
            await db.commit()
            return BilingualContentService._map_job(job)

        if int(vi_row.source_version) > int(job.source_version):
            job.status = "stale"
            job.updated_at = now
            await db.commit()
            return BilingualContentService._map_job(job)

        job.attempts = int(job.attempts) + 1
        fn = translator or _default_ai_translator

        try:
            translated_en = await fn(vi_row.value, protected_terms or [])
        except Exception as exc:
            job.error_code = "TRANSLATION_PROVIDER_ERROR"
            job.error_message = str(exc)[:500]
            job.status = "failed" if job.attempts >= int(job.max_attempts) else "pending"
            job.updated_at = now
            TRANSLATION_JOB_FAILED_TOTAL.labels(error_code=job.error_code).inc()
            await AuditService.log_event(
                db,
                action="i18n.translation.failed",
                resource_type="translation_job",
                user_id=job.requested_by,
                resource_id=job.id,
                metadata={
                    "job_id": str(job.id),
                    "entity_type": job.entity_type,
                    "field_name": job.field_name,
                    "attempts": job.attempts,
                    "error_code": job.error_code,
                },
            )
            await db.commit()
            return BilingualContentService._map_job(job)

        validation = TranslationValidator.validate(
            source_vi=vi_row.value,
            translated_en=translated_en,
            protected_terms=protected_terms,
        )
        if not validation.valid:
            job.error_code = validation.error_code
            job.error_message = validation.error_message
            job.status = "failed" if job.attempts >= int(job.max_attempts) else "pending"
            job.updated_at = now
            TRANSLATION_JOB_FAILED_TOTAL.labels(
                error_code=validation.error_code or "VALIDATION_ERROR"
            ).inc()
            await AuditService.log_event(
                db,
                action="i18n.translation.validation_failed",
                resource_type="translation_job",
                user_id=job.requested_by,
                resource_id=job.id,
                metadata={
                    "job_id": str(job.id),
                    "error_code": validation.error_code,
                    "missing_tokens": validation.missing_tokens,
                },
            )
            await db.commit()
            return BilingualContentService._map_job(job)

        en_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == job.entity_type,
                LocalizedContent.entity_id == job.entity_id,
                LocalizedContent.field_name == job.field_name,
                LocalizedContent.locale == "en",
            )
        )
        if en_row is None:
            en_row = LocalizedContent(
                id=uuid.uuid4(),
                entity_type=job.entity_type,
                entity_id=job.entity_id,
                field_name=job.field_name,
                locale="en",
                value=translated_en.strip(),
                source_version=int(job.source_version),
                translation_status="ready",
                created_at=now,
                updated_at=now,
            )
            db.add(en_row)
        else:
            en_row.value = translated_en.strip()
            en_row.source_version = int(job.source_version)
            en_row.translation_status = "ready"
            en_row.updated_at = now

        job.status = "ready"
        job.error_code = None
        job.error_message = None
        job.completed_at = now
        job.updated_at = now
        await db.commit()
        return BilingualContentService._map_job(job)

    @staticmethod
    async def get_localized_field(
        db: AsyncSession,
        *,
        entity_type: str,
        entity_id: uuid.UUID,
        field_name: str,
        locale: Literal["vi", "en"],
    ) -> LocalizedFieldResponse:
        vi_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == entity_type,
                LocalizedContent.entity_id == entity_id,
                LocalizedContent.field_name == field_name,
                LocalizedContent.locale == "vi",
            )
        )
        if vi_row is None:
            raise AppException(
                code="LOCALIZED_CONTENT_NOT_FOUND",
                message="Localized source content not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        if locale == "vi":
            return LocalizedFieldResponse(
                entity_type=entity_type,
                entity_id=entity_id,
                field_name=field_name,
                requested_locale="vi",
                resolved_locale="vi",
                value=vi_row.value,
                source_version=int(vi_row.source_version),
                translation_status="ready",
                reviewed_at=vi_row.reviewed_at,
                updated_at=vi_row.updated_at,
            )

        # CR-CP-002 (d) & (e): In EN mode, NEVER return stale EN or raw Vietnamese prose
        en_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == entity_type,
                LocalizedContent.entity_id == entity_id,
                LocalizedContent.field_name == field_name,
                LocalizedContent.locale == "en",
            )
        )
        if (
            en_row is not None
            and en_row.translation_status == "ready"
            and int(en_row.source_version) == int(vi_row.source_version)
        ):
            return LocalizedFieldResponse(
                entity_type=entity_type,
                entity_id=entity_id,
                field_name=field_name,
                requested_locale="en",
                resolved_locale="en",
                value=en_row.value,
                source_version=int(en_row.source_version),
                translation_status="ready",
                reviewed_at=en_row.reviewed_at,
                updated_at=en_row.updated_at,
            )

        fallback_status = en_row.translation_status if en_row is not None else "pending"
        if en_row is not None and int(en_row.source_version) != int(vi_row.source_version):
            fallback_status = "stale"
        return LocalizedFieldResponse(
            entity_type=entity_type,
            entity_id=entity_id,
            field_name=field_name,
            requested_locale="en",
            resolved_locale="en",
            value=None,
            source_version=int(vi_row.source_version),
            translation_status=fallback_status,
            fallback_notice="English translation in progress",
            updated_at=en_row.updated_at if en_row else vi_row.updated_at,
        )

    @staticmethod
    async def update_user_translation_override(
        db: AsyncSession,
        *,
        user: User,
        entity_type: str,
        entity_id: uuid.UUID,
        field_name: str,
        req: UpdateTranslationReviewRequest,
    ) -> LocalizedFieldResponse:
        vi_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == entity_type,
                LocalizedContent.entity_id == entity_id,
                LocalizedContent.field_name == field_name,
                LocalizedContent.locale == "vi",
            )
        )
        if vi_row is None:
            raise AppException(
                code="LOCALIZED_CONTENT_NOT_FOUND",
                message="Original Vietnamese source content not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        validation = TranslationValidator.validate(
            source_vi=vi_row.value,
            translated_en=req.value_en.strip(),
            protected_terms=req.protected_terms,
        )
        if not validation.valid:
            raise AppException(
                code=validation.error_code or "TRANSLATION_VALIDATION_FAILED",
                message=validation.error_message or "English translation validation failed.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        now = datetime.now(UTC)
        en_row = await db.scalar(
            select(LocalizedContent).where(
                LocalizedContent.entity_type == entity_type,
                LocalizedContent.entity_id == entity_id,
                LocalizedContent.field_name == field_name,
                LocalizedContent.locale == "en",
            )
        )
        if en_row is None:
            en_row = LocalizedContent(
                id=uuid.uuid4(),
                entity_type=entity_type,
                entity_id=entity_id,
                field_name=field_name,
                locale="en",
                value=req.value_en.strip(),
                source_version=int(vi_row.source_version),
                translation_status="ready",
                reviewed_at=now,
                created_at=now,
                updated_at=now,
            )
            db.add(en_row)
        else:
            en_row.value = req.value_en.strip()
            en_row.source_version = int(vi_row.source_version)
            en_row.translation_status = "ready"
            en_row.reviewed_at = now
            en_row.updated_at = now

        await AuditService.log_event(
            db,
            action="i18n.translation.manual_review",
            resource_type="localized_content",
            user_id=user.id,
            resource_id=en_row.id,
            metadata={
                "entity_type": entity_type,
                "entity_id": str(entity_id),
                "field_name": field_name,
                "source_version": int(vi_row.source_version),
            },
        )
        await db.commit()
        return LocalizedFieldResponse(
            entity_type=entity_type,
            entity_id=entity_id,
            field_name=field_name,
            requested_locale="en",
            resolved_locale="en",
            value=en_row.value,
            source_version=int(en_row.source_version),
            translation_status="ready",
            reviewed_at=en_row.reviewed_at,
            updated_at=en_row.updated_at,
        )

    @staticmethod
    async def retry_translation_job(
        db: AsyncSession,
        *,
        user: User,
        job_id: uuid.UUID,
        translator: TranslatorFn | None = None,
    ) -> TranslationJobResponse:
        """Reset a failed/pending job owned by user and re-process it (Group D2)."""
        job = await db.scalar(
            select(TranslationJob).where(
                TranslationJob.id == job_id,
                TranslationJob.requested_by == user.id,
            )
        )
        if job is None:
            raise AppException(
                code="TRANSLATION_JOB_NOT_FOUND",
                message="Translation job not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if job.status == "needs_review" and job.error_code == "CONSENT_REQUIRED":
            profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
            if not (profile and profile.bilingual_auto_translate_consent):
                raise AppException(
                    code="CONSENT_REQUIRED",
                    message=(
                        "Enable bilingual_auto_translate_consent before retrying a sensitive job."
                    ),
                    status_code=status.HTTP_403_FORBIDDEN,
                )
        now = datetime.now(UTC)
        job.status = "pending"
        job.attempts = 0
        job.error_code = None
        job.error_message = None
        job.updated_at = now
        await db.commit()
        return await BilingualContentService.process_translation_job(
            db,
            job_id=job.id,
            translator=translator,
        )
