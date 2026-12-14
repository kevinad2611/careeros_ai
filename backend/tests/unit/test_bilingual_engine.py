import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.modules.auth.models import User
from app.modules.i18n.models import LocalizedContent, TranslationJob
from app.modules.i18n.schemas import SaveSourceContentRequest
from app.modules.i18n.service import BilingualContentService
from app.modules.i18n.validator import TranslationValidator
from app.modules.profile.models import UserProfile


def _make_user() -> User:
    return User(
        id=uuid.uuid4(),
        email="hung@careeros.ai",
        full_name="Trần Mạnh Hùng",
        is_active=True,
    )


def test_cr_cp_002_f_validator_preserves_uuid_email_url_amount_codes_and_names() -> None:
    src_vi = (
        "Hồ sơ của Trần Mạnh Hùng (ID 550e8400-e29b-41d4-a716-446655440000), "
        "email hung@careeros.ai, xem tại https://careeros.ai/p/hung. "
        "Chứng chỉ AZ-104 và ISO-27001, gói 99.000 VNĐ, mã đơn ORD-20261214-ABCD1234."
    )
    good_en = (
        "Profile of Trần Mạnh Hùng (ID 550e8400-e29b-41d4-a716-446655440000), "
        "email hung@careeros.ai, view at https://careeros.ai/p/hung. "
        "Certifications AZ-104 and ISO-27001, plan 99,000 VND, order ORD-20261214-ABCD1234."
    )
    ok = TranslationValidator.validate(
        source_vi=src_vi,
        translated_en=good_en,
        protected_terms=["Trần Mạnh Hùng"],
    )
    assert ok.valid is True
    assert ok.missing_tokens == []

    # Mutating cert code or dropping email MUST fail validation
    bad_en = good_en.replace("AZ-104", "AZ-999").replace("hung@careeros.ai", "other@example.com")
    fail = TranslationValidator.validate(
        source_vi=src_vi,
        translated_en=bad_en,
        protected_terms=["Trần Mạnh Hùng"],
    )
    assert fail.valid is False
    assert fail.error_code == "PROTECTED_TOKEN_MISMATCH"
    assert "AZ-104" in fail.missing_tokens
    assert "hung@careeros.ai" in fail.missing_tokens


def test_cr_cp_002_e_validator_rejects_vietnamese_leakage_in_english() -> None:
    src_vi = "Quản trị hệ thống Windows Server và mạng Cisco tại nhà máy."
    leaked_en = "System administration for Windows Server và mạng Cisco at the plant."
    res = TranslationValidator.validate(source_vi=src_vi, translated_en=leaked_en)
    assert res.valid is False
    assert res.error_code == "VIETNAMESE_LEAKAGE_DETECTED"


@pytest.mark.asyncio
async def test_cr_cp_002_d_updating_vietnamese_marks_en_stale_and_hides_stale_en() -> None:
    now = datetime.now(UTC)
    user = _make_user()
    entity_id = uuid.uuid4()
    vi_row = LocalizedContent(
        id=uuid.uuid4(),
        entity_type="user_profile",
        entity_id=entity_id,
        field_name="bio",
        locale="vi",
        value="Phiên bản 1 tiếng Việt",
        source_version=1,
        translation_status="ready",
        created_at=now,
        updated_at=now,
    )
    en_row = LocalizedContent(
        id=uuid.uuid4(),
        entity_type="user_profile",
        entity_id=entity_id,
        field_name="bio",
        locale="en",
        value="Version 1 in English",
        source_version=1,
        translation_status="ready",
        created_at=now,
        updated_at=now,
    )

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[vi_row, en_row])

    saved = await BilingualContentService.save_vietnamese_source(
        db,
        user=user,
        req=SaveSourceContentRequest(
            entity_type="user_profile",
            entity_id=entity_id,
            field_name="bio",
            value_vi="Phiên bản 2 tiếng Việt đã cập nhật",
            is_sensitive=False,
        ),
    )
    assert saved.source_content.source_version == 2
    assert en_row.translation_status == "stale"
    assert saved.translation_job is not None
    assert saved.translation_job.status == "pending"
    assert saved.translation_job.source_version == 2

    # Reading EN locale MUST NOT return stale Version 1 EN or raw Vietnamese
    db.scalar = AsyncMock(side_effect=[vi_row, en_row])
    en_view = await BilingualContentService.get_localized_field(
        db,
        entity_type="user_profile",
        entity_id=entity_id,
        field_name="bio",
        locale="en",
    )
    assert en_view.value is None
    assert en_view.translation_status == "stale"
    assert en_view.fallback_notice == "English translation in progress"


@pytest.mark.asyncio
async def test_cr_cp_002_g_translation_timeout_retries_audits_and_preserves_vietnamese() -> None:
    now = datetime.now(UTC)
    entity_id = uuid.uuid4()
    vi_row = LocalizedContent(
        id=uuid.uuid4(),
        entity_type="experience",
        entity_id=entity_id,
        field_name="description",
        locale="vi",
        value="Triển khai hệ thống Microsoft 365 cho 500 nhân sự.",
        source_version=1,
        translation_status="ready",
        created_at=now,
        updated_at=now,
    )
    job = TranslationJob(
        id=uuid.uuid4(),
        entity_type="experience",
        entity_id=entity_id,
        field_name="description",
        source_locale="vi",
        target_locale="en",
        source_version=1,
        status="pending",
        attempts=2,
        max_attempts=3,
        is_sensitive=False,
        created_at=now,
        updated_at=now,
    )

    async def _failing_translator(_src: str, _terms: list[str]) -> str:
        raise TimeoutError("AI Gateway timeout after 7.5s")

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[job, vi_row])

    result = await BilingualContentService.process_translation_job(
        db,
        job_id=job.id,
        translator=_failing_translator,
    )
    assert result.status == "failed"
    assert result.attempts == 3
    assert result.error_code == "TRANSLATION_PROVIDER_ERROR"
    # Original Vietnamese source is 100% preserved
    assert vi_row.value == "Triển khai hệ thống Microsoft 365 cho 500 nhân sự."
    assert vi_row.translation_status == "ready"
    db.add.assert_called()  # AuditLog recorded


@pytest.mark.asyncio
async def test_sensitive_content_without_consent_blocks_external_translation() -> None:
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
    db.scalar = AsyncMock(side_effect=[None, None, profile])

    res = await BilingualContentService.save_vietnamese_source(
        db,
        user=user,
        req=SaveSourceContentRequest(
            entity_type="salary_report",
            entity_id=uuid.uuid4(),
            field_name="notes",
            value_vi="Mức lương đề xuất 50.000.000 VNĐ/tháng.",
            is_sensitive=True,
        ),
    )
    assert res.source_content.value == "Mức lương đề xuất 50.000.000 VNĐ/tháng."
    assert res.translation_job is not None
    assert res.translation_job.status == "needs_review"
    assert res.translation_job.error_code == "CONSENT_REQUIRED"
