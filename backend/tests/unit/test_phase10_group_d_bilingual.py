import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.auth.models import User
from app.modules.i18n.models import LocalizedContent, TranslationJob
from app.modules.i18n.schemas import LocalePreferencesRequest
from app.modules.i18n.service import BilingualContentService
from app.modules.profile.models import UserProfile


def _make_user() -> User:
    return User(
        id=uuid.uuid4(),
        email="bilingual@careeros.ai",
        full_name="Trần Mạnh Hùng",
        is_active=True,
    )


@pytest.mark.asyncio
async def test_d3_updating_bilingual_consent_records_audit_history() -> None:
    now = datetime.now(UTC)
    user = _make_user()
    profile = UserProfile(
        id=uuid.uuid4(),
        user_id=user.id,
        preferred_locale="vi",
        bilingual_auto_translate_consent=False,
        created_at=now,
        updated_at=now,
    )
    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(return_value=profile)

    res = await BilingualContentService.update_locale_preferences(
        db,
        user=user,
        req=LocalePreferencesRequest(
            preferred_locale="en",
            bilingual_auto_translate_consent=True,
        ),
    )
    assert res.preferred_locale == "en"
    assert res.bilingual_auto_translate_consent is True
    assert profile.bilingual_auto_translate_consent is True
    db.add.assert_called()  # AuditLog(action="i18n.consent.updated") recorded
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_d2_retry_failed_translation_job_succeeds_and_saves_english() -> None:
    now = datetime.now(UTC)
    user = _make_user()
    entity_id = uuid.uuid4()
    vi_row = LocalizedContent(
        id=uuid.uuid4(),
        entity_type="user_profile",
        entity_id=entity_id,
        field_name="bio",
        locale="vi",
        value="Chuyên viên IT với chứng chỉ AZ-104 tại ECCO.",
        source_version=1,
        translation_status="ready",
        created_at=now,
        updated_at=now,
    )
    failed_job = TranslationJob(
        id=uuid.uuid4(),
        entity_type="user_profile",
        entity_id=entity_id,
        field_name="bio",
        source_locale="vi",
        target_locale="en",
        source_version=1,
        status="failed",
        attempts=3,
        max_attempts=3,
        error_code="TRANSLATION_PROVIDER_ERROR",
        is_sensitive=False,
        requested_by=user.id,
        created_at=now,
        updated_at=now,
    )

    async def _ok_translator(_src: str, _terms: list[str]) -> str:
        return "IT Specialist with AZ-104 certification at ECCO."

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[failed_job, failed_job, vi_row, None])

    retried = await BilingualContentService.retry_translation_job(
        db,
        user=user,
        job_id=failed_job.id,
        translator=_ok_translator,
    )
    assert retried.status == "ready"
    assert retried.attempts == 1
    assert retried.error_code is None


@pytest.mark.asyncio
async def test_d2_retry_sensitive_job_without_consent_blocked_403() -> None:
    now = datetime.now(UTC)
    user = _make_user()
    profile = UserProfile(
        id=uuid.uuid4(),
        user_id=user.id,
        preferred_locale="vi",
        bilingual_auto_translate_consent=False,
        created_at=now,
        updated_at=now,
    )
    blocked_job = TranslationJob(
        id=uuid.uuid4(),
        entity_type="salary_report",
        entity_id=uuid.uuid4(),
        field_name="notes",
        source_locale="vi",
        target_locale="en",
        source_version=1,
        status="needs_review",
        attempts=0,
        max_attempts=3,
        error_code="CONSENT_REQUIRED",
        is_sensitive=True,
        requested_by=user.id,
        created_at=now,
        updated_at=now,
    )
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[blocked_job, profile])

    with pytest.raises(AppException) as exc:
        await BilingualContentService.retry_translation_job(db, user=user, job_id=blocked_job.id)
    assert exc.value.code == "CONSENT_REQUIRED"
    assert exc.value.status_code == 403
