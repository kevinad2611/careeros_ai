import io
import json
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import jwt
import pytest
from docx import Document
from httpx import AsyncClient
from pypdf import PdfWriter

from app.core.config import get_settings
from app.core.database import get_db
from app.main import app
from app.modules.ai_gateway.providers.base import BaseAIProvider
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.auth.models import User
from app.modules.resume.models import Resume
from app.modules.resume.parser import MAX_RESUME_SIZE_BYTES
from app.modules.resume.router import ai_resume_rate_limit, get_resume_service
from app.modules.resume.service import ResumeService
from app.modules.subscription.quota import require_ai_quota


def _make_jwt(subject: str) -> str:
    settings = get_settings()
    return jwt.encode(
        {
            "sub": subject,
            "email": "resume@careeros.ai",
            "exp": datetime.now(UTC) + timedelta(hours=1),
        },
        settings.supabase_jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def _create_docx_bytes(text: str) -> bytes:
    buf = io.BytesIO()
    doc = Document()
    doc.add_paragraph(text)
    doc.save(buf)
    return buf.getvalue()


def _create_blank_pdf_bytes() -> bytes:
    buf = io.BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    writer.write(buf)
    return buf.getvalue()


class FakeProvider(BaseAIProvider):
    def __init__(self, provider_name: AIProviderName, payload: dict[str, object]) -> None:
        self.provider_name = provider_name
        self._payload = payload

    async def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> ProviderCallResult:
        return ProviderCallResult(
            provider=self.provider_name,
            model=model,
            raw_text=json.dumps(self._payload),
            prompt_tokens=500,
            completion_tokens=300,
            latency_ms=1200,
        )


@pytest.fixture(autouse=True)
def reset_overrides():
    async def noop_rl() -> None:
        return None

    app.dependency_overrides[ai_resume_rate_limit] = noop_rl
    app.dependency_overrides[require_ai_quota] = noop_rl
    yield
    app.dependency_overrides.clear()


async def test_fr011_and_fr012_upload_valid_docx_parses_and_stores_in_r2(
    client: AsyncClient,
) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="resume@careeros.ai",
        full_name="Nguyen Van A",
        user_class="engineer",
        is_active=True,
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=user)
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    mock_storage = MagicMock()
    mock_storage.upload_bytes.return_value = "https://cdn.careeros.ai/resumes/test.docx"

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=mock_storage
    )

    docx_bytes = _create_docx_bytes(
        "Nguyen Van A - Experience: 4 years Linux, Docker, AWS IAM, Python. Skills: Linux, SQL."
    )
    token = _make_jwt(str(supabase_uid))
    resp = await client.post(
        "/api/v1/resume/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("cv_nguyen_a.docx", docx_bytes, "application/octet-stream")},
    )

    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["parse_status"] == "parsed"
    assert data["extracted_char_count"] > 40
    assert data["file_url"] == "https://cdn.careeros.ai/resumes/test.docx"
    mock_storage.upload_bytes.assert_called_once()


async def test_fr011_upload_rejects_spoofed_file_422_and_oversize_413(
    client: AsyncClient,
) -> None:
    supabase_uid = uuid.uuid4()
    user = User(
        id=uuid.uuid4(),
        supabase_uid=supabase_uid,
        email="resume@careeros.ai",
        full_name="Test",
        user_class="it_support",
        is_active=True,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=user)
    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=MagicMock()
    )

    token = _make_jwt(str(supabase_uid))

    # Spoofed PDF (plain text renamed .pdf)
    bad_resp = await client.post(
        "/api/v1/resume/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("fake.pdf", b"not a real pdf binary", "application/pdf")},
    )
    assert bad_resp.status_code == 422
    assert bad_resp.json()["error"]["code"] == "INVALID_FILE_TYPE"

    # Scanned blank PDF (no text layer)
    scanned_resp = await client.post(
        "/api/v1/resume/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("scanned.pdf", _create_blank_pdf_bytes(), "application/pdf")},
    )
    assert scanned_resp.status_code == 422
    assert scanned_resp.json()["error"]["code"] == "SCANNED_PDF_UNSUPPORTED"

    # Oversize > 10MB
    oversize_resp = await client.post(
        "/api/v1/resume/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("big.pdf", b"%PDF-" + b"0" * MAX_RESUME_SIZE_BYTES, "application/pdf")},
    )
    assert oversize_resp.status_code == 413
    assert oversize_resp.json()["error"]["code"] == "FILE_TOO_LARGE"


async def test_fr013_to_fr015_analyze_resume_via_ai_gateway(client: AsyncClient) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    resume_id = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="resume@careeros.ai",
        full_name="Nguyen Van A",
        user_class="engineer",
        is_active=True,
    )
    resume = Resume(
        id=resume_id,
        user_id=user_id,
        file_name="cv.docx",
        file_url="https://cdn.careeros.ai/resumes/cv.docx",
        r2_object_key="resumes/cv.docx",
        mime_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        file_size_bytes=2048,
        parsed_text="Experienced IT Support & Linux Engineer with AWS IAM and Docker skills.",
        parsed_sections={"experience": "present", "skills": "present"},
        parse_status="parsed",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[user, resume])
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    ai_payload = {
        "ats_score": 84,
        "score_breakdown": {"keywords": 82, "formatting": 90, "impact": 78, "completeness": 86},
        "summary": "Strong IT Support & Linux specialist transitioning to Cloud Security.",
        "extracted_skills": ["Linux", "AWS IAM", "Docker", "Bash"],
        "strengths": [
            "Clear technical stack alignment",
            "Concise formatting",
            "Relevant infrastructure hands-on work",
        ],
        "weaknesses": [
            "Missing quantified SLA metrics",
            "No Terraform or IaC keywords",
            "Missing certifications section",
        ],
        "recommendations": [
            {
                "priority": "high",
                "section": "experience",
                "suggestion": "Add quantified uptime/SLA numbers for managed Linux servers.",
            },
            {
                "priority": "medium",
                "section": "skills",
                "suggestion": "Highlight IAM policy automation and SIEM tooling.",
            },
            {
                "priority": "low",
                "section": "certifications",
                "suggestion": "Include target or in-progress AWS Security certification.",
            },
        ],
    }
    fake_gpt5 = FakeProvider(AIProviderName.OPENAI, ai_payload)
    gateway = AIGatewayService(
        providers={
            AIProviderName.OPENAI: fake_gpt5,
            AIProviderName.ANTHROPIC: fake_gpt5,
            AIProviderName.GOOGLE: fake_gpt5,
            AIProviderName.OLLAMA: fake_gpt5,
        }
    )

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=MagicMock(),
        ai_gateway=gateway,
    )

    token = _make_jwt(str(supabase_uid))
    resp = await client.post(
        "/api/v1/resume/analyze",
        headers={"Authorization": f"Bearer {token}"},
        json={"resume_id": str(resume_id), "target_role": "Cloud Security Engineer"},
    )

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["ats_score"] == 84
    assert len(data["extracted_skills"]) == 4
    assert len(data["strengths"]) >= 3
    assert len(data["weaknesses"]) >= 3
    assert len(data["recommendations"]) >= 3
    assert data["latency_ms"] < 10000


def test_cv_builder_enforces_zero_hallucination_and_renders_ats_pdf_docx() -> None:
    import io
    from datetime import date

    from docx import Document
    from pypdf import PdfReader

    from app.core.i18n import OutputLanguage
    from app.modules.auth.schemas import UserClass
    from app.modules.profile.schemas import (
        CertificationItem,
        EducationItem,
        ExperienceItem,
        ProfileResponse,
        SkillItem,
        SkillProficiency,
    )
    from app.modules.resume.cv_builder import (
        apply_language_repairs,
        build_grounded_cv_document,
        find_mixed_language_leaks,
        has_vietnamese_diacritics,
        render_ats_cv_docx,
        render_ats_cv_pdf,
    )
    from app.modules.resume.schemas import GeneratedCVLLMOutput

    profile = ProfileResponse(
        full_name="Trần Mạnh Hùng",
        title="IT Manager",
        user_class=UserClass.IT_MANAGER,
        current_role="IT Specialist",
        target_role="IT Manager",
        location="TP. Hồ Chí Minh",
        bio="8 years managing enterprise Microsoft 365 and Cisco network infrastructure.",
        experiences=[
            ExperienceItem(
                company="ECCO Vietnam Co., Ltd.",
                position="IT Specialist",
                start_date=date(2018, 10, 1),
                end_date=None,
                is_current=True,
                description="Managed Microsoft 365, Azure AD, and Cisco networks.",
            )
        ],
        educations=[
            EducationItem(
                institution="HCMUT",
                degree="Bachelor of Engineering",
                field_of_study="Information Technology",
                start_year=2012,
                end_year=2016,
            )
        ],
        skills=[
            SkillItem(name="Microsoft 365", proficiency=SkillProficiency.EXPERT),
            SkillItem(name="Đám mây & Định danh", proficiency=SkillProficiency.ADVANCED),
            SkillItem(name="Phân tích dữ liệu", proficiency=SkillProficiency.ADVANCED),
        ],
        certifications=[
            CertificationItem(
                name="ITIL 4 Foundation",
                issuer="AXELOS",
                issue_date=date(2023, 5, 1),
            )
        ],
        completeness_score=95,
    )

    # Simulate LLM translating real VI skills by source_index, attempting fake index=99 skill,
    # fake experience/education indices, and unverified metrics (99.99%, $50M)
    hallucinated_llm = GeneratedCVLLMOutput.model_validate(
        {
            "headline": "IT Manager & Infrastructure Lead",
            "localized_location": "Ho Chi Minh City, Vietnam",
            "professional_summary": (
                "IT specialist with 8 years managing Microsoft 365 and Cisco infrastructure."
            ),
            "skill_groups": [
                {
                    "category": "Cloud & Identity",
                    "skills": [
                        {"source_index": 0, "localized_name": "Microsoft 365"},
                        {"source_index": 1, "localized_name": "Cloud & Identity"},
                        {"source_index": 99, "localized_name": "Quantum Blockchain AI"},
                    ],
                }
            ],
            "experiences": [
                {
                    "source_index": 0,
                    "position": "IT Specialist",
                    "company": "ECCO Vietnam Co., Ltd.",
                    "bullets": [
                        "Administered Microsoft 365 and Azure AD across operations.",
                        "Increased company profits by 99.99% with $50M savings.",
                    ],
                },
                {
                    "source_index": 99,
                    "position": "Fake CTO",
                    "company": "Hallucinated Corp",
                    "bullets": ["Invented role that does not exist in DB."],
                },
            ],
            "educations": [
                {
                    "source_index": 0,
                    "degree": "Bachelor of Engineering",
                    "field_of_study": "Information Technology",
                    "institution": "HCMUT",
                },
                {
                    "source_index": 7,
                    "degree": "Fake PhD",
                    "institution": "Fake University",
                },
            ],
            "certifications": [
                {
                    "source_index": 0,
                    "name": "ITIL 4 Foundation",
                    "issuer": "AXELOS",
                }
            ],
        }
    )

    doc, grounding, checklist = build_grounded_cv_document(
        profile=profile,
        email="hung@careeros.ai",
        llm_output=hallucinated_llm,
        language=OutputLanguage.EN,
    )

    # Hallucinated experience/education dropped; DB dates anchored exactly
    assert len(doc.experiences) == 1
    assert doc.experiences[0].start_date == "10/2018"
    assert doc.experiences[0].is_current is True
    assert len(doc.educations) == 1
    assert doc.educations[0].start_year == 2012
    assert doc.educations[0].end_year == 2016
    assert len(doc.certifications) == 1
    assert doc.certifications[0].issue_date == "05/2023"

    # Hallucinated skill index=99 filtered out; VI skills localized cleanly to 100% EN!
    all_emitted_skills = {s for grp in doc.skill_groups for s in grp.skills}
    assert "Quantum Blockchain AI" not in all_emitted_skills
    assert all_emitted_skills == {"Microsoft 365", "Cloud & Identity", "Data Analytics"}
    assert "Quantum Blockchain AI" in grounding.filtered_unverified_skills
    assert grounding.language_purity_passed is True
    assert all(not has_vietnamese_diacritics(s) for s in all_emitted_skills)

    # Verify mixed-language leak detector & repair pass catches residual VI diacritics in EN
    dirty_doc = doc.model_copy(
        update={
            "skill_groups": [
                doc.skill_groups[0].model_copy(
                    update={"skills": ["Microsoft 365", "Hệ thống Sản xuất OT"]}
                )
            ]
        }
    )
    leaks = find_mixed_language_leaks(dirty_doc, OutputLanguage.EN)
    assert "skill_group.0.skill.1" in leaks
    repaired_doc, repaired_keys = apply_language_repairs(dirty_doc, {}, OutputLanguage.EN)
    assert "skill_group.0.skill.1" in repaired_keys
    assert find_mixed_language_leaks(repaired_doc, OutputLanguage.EN) == {}
    assert repaired_doc.skill_groups[0].skills[1] == "OT Manufacturing Systems"

    # Hallucinated percentages/currency detected and sanitized
    assert grounding.unverified_numbers_detected
    joined_bullets = " ".join(doc.experiences[0].bullets)
    assert "99.99%" not in joined_bullets
    assert "$50M" not in joined_bullets
    assert len(checklist) == 8
    assert all(item.passed for item in checklist)

    # Rendered PDF & DOCX are valid, ATS-readable, and contain zero VI diacritics outside full_name
    pdf_bytes = render_ats_cv_pdf(doc, language=OutputLanguage.EN)
    assert pdf_bytes.startswith(b"%PDF-")
    extracted_pdf = "\n".join(
        page.extract_text() or "" for page in PdfReader(io.BytesIO(pdf_bytes)).pages
    )
    assert "WORK EXPERIENCE" in extracted_pdf
    assert "ECCO Vietnam" in extracted_pdf
    assert "Data Analytics" in extracted_pdf
    assert not has_vietnamese_diacritics(extracted_pdf.replace("Trần Mạnh Hùng", ""))

    docx_bytes = render_ats_cv_docx(doc, language=OutputLanguage.EN)
    parsed_docx = Document(io.BytesIO(docx_bytes))
    docx_text = "\n".join(p.text for p in parsed_docx.paragraphs)
    assert "PROFESSIONAL SUMMARY" in docx_text
    assert "Microsoft 365" in docx_text


async def test_generate_from_profile_rejects_empty_profile_422(client: AsyncClient) -> None:
    from unittest.mock import patch

    from app.modules.auth.schemas import UserClass
    from app.modules.profile.schemas import ProfileResponse

    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="empty@careeros.ai",
        full_name="Empty Profile",
        user_class="engineer",
        is_active=True,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=user)
    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=MagicMock(),
        ai_gateway=MagicMock(),
    )

    empty_profile = ProfileResponse(
        full_name="Empty Profile",
        user_class=UserClass.ENGINEER,
        completeness_score=10,
    )
    with patch(
        "app.modules.resume.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=empty_profile),
    ):
        resp = await client.post(
            "/api/v1/resume/generate-from-profile",
            headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
            json={"language": "vi"},
        )
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "PROFILE_DATA_INSUFFICIENT"


async def test_match_resume_with_jd_returns_score_keywords_and_rewrites(
    client: AsyncClient,
) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    resume_id = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="jd@careeros.ai",
        full_name="Trần Mạnh Hùng",
        user_class="it_manager",
        is_active=True,
    )
    resume = Resume(
        id=resume_id,
        user_id=user_id,
        file_name="CV_ATS_Tran_Manh_Hung_EN.pdf",
        file_url="https://cdn.careeros.ai/resumes/cv.pdf",
        r2_object_key="resumes/u1/r1.pdf",
        mime_type="application/pdf",
        file_size_bytes=52000,
        parsed_text="Managed Microsoft 365, Azure AD, Cisco Networking, and Power BI dashboards.",
        parsed_sections={"experience": "Managed Microsoft 365 and Cisco networks."},
        parse_status="parsed",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[user, resume])
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()
    experiences_result = MagicMock()
    experiences_result.all = MagicMock(return_value=[])
    mock_db.scalars = AsyncMock(return_value=experiences_result)

    jd_payload = {
        "match_score": 78,
        "summary": (
            "CV phù hợp tốt về hạ tầng Microsoft 365 và mạng Cisco, cần làm rõ ITIL và ngân sách."
        ),
        "matched_keywords": ["Microsoft 365", "Azure AD", "Cisco Networking", "Power BI"],
        "missing_keywords": ["ITIL v4", "IT Budget Management", "ISO 27001"],
        "rewrite_suggestions": [
            {
                "section": "Kinh nghiệm làm việc",
                "current_excerpt": "Managed Microsoft 365, Azure AD, and Cisco networks.",
                "suggested_rewrite": (
                    "Quản trị tập trung Microsoft 365, Azure AD và hạ tầng mạng Cisco "
                    "theo quy trình vận hành chuẩn hóa và kiểm soát bảo mật đầu cuối."
                ),
                "reason": "Nhấn mạnh quy trình vận hành và bảo mật sát yêu cầu JD.",
            },
            {
                "section": "Tóm tắt chuyên môn",
                "current_excerpt": "Managed Microsoft 365 and Power BI dashboards.",
                "suggested_rewrite": (
                    "Chuyên viên hạ tầng CNTT giàu kinh nghiệm vận hành Microsoft 365 và "
                    "xây dựng báo cáo KPI vận hành trên Power BI cho cấp quản lý."
                ),
                "reason": "Tăng mức độ liên kết với vai trò quản trị vận hành CNTT trong JD.",
            },
        ],
    }
    fake_ai = FakeProvider(AIProviderName.OPENAI, jd_payload)
    gateway = AIGatewayService(
        providers={
            AIProviderName.OPENAI: fake_ai,
            AIProviderName.ANTHROPIC: fake_ai,
            AIProviderName.GOOGLE: fake_ai,
            AIProviderName.OLLAMA: fake_ai,
        }
    )

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=MagicMock(),
        ai_gateway=gateway,
    )

    resp = await client.post(
        "/api/v1/resume/match-jd",
        headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
        json={
            "resume_id": str(resume_id),
            "job_title": "IT Manager",
            "job_description": (
                "We are looking for an IT Manager experienced in Microsoft 365, Azure AD, "
                "Cisco Networking, ITIL v4 governance, ISO 27001 compliance, and IT budgeting."
            ),
            "language": "vi",
        },
    )
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert body["match_score"] == 78
    assert "ITIL v4" in body["missing_keywords"]
    assert len(body["rewrite_suggestions"]) == 2
    # P8.13: result is persisted and returned with stable ids + sync metadata
    assert body["match_id"]
    assert body["job_description"].startswith("We are looking for an IT Manager")
    first, second = body["rewrite_suggestions"]
    assert first["id"] and first["sync_status"] == "unsynced"
    assert second["target_profile_section"] == "summary"
    added_types = {type(call.args[0]).__name__ for call in mock_db.add.call_args_list}
    assert {"ResumeJDMatch", "ResumeJDSuggestion"} <= added_types


def _make_experience(user_id: uuid.UUID, description: str, position: str = "IT Specialist"):
    from datetime import date

    from app.modules.profile.models import Experience

    return Experience(
        id=uuid.uuid4(),
        user_id=user_id,
        company="ECCO Vietnam",
        position=position,
        start_date=date(2018, 10, 1),
        is_current=True,
        description=description,
        sort_order=0,
    )


def test_p813_resolve_target_matches_experience_by_excerpt_and_summary_by_section() -> None:
    from app.modules.resume.schemas import JDSyncSection
    from app.modules.resume.service import resolve_jd_suggestion_target

    uid = uuid.uuid4()
    exp_a = _make_experience(uid, "- Administer Microsoft 365 and Azure AD for 500 users.")
    exp_b = _make_experience(uid, "- Support OT production lines.", position="IT Support")

    section, item_id, label = resolve_jd_suggestion_target(
        "Work Experience", "Administer Microsoft 365 and Azure AD for 500 users.", [exp_a, exp_b]
    )
    assert section == JDSyncSection.EXPERIENCE
    assert item_id == exp_a.id
    assert label == "IT Specialist @ ECCO Vietnam"

    section, item_id, _ = resolve_jd_suggestion_target(
        "Tóm tắt chuyên môn", "Dedicated IT professional", [exp_a, exp_b]
    )
    assert section == JDSyncSection.SUMMARY
    assert item_id is None

    # Ambiguous: generic experience section with multiple roles -> user must choose
    section, item_id, _ = resolve_jd_suggestion_target(
        "Kinh nghiệm làm việc", "Completely unrelated sentence here", [exp_a, exp_b]
    )
    assert section is None and item_id is None


def test_p813_apply_rewrite_replace_in_place_and_append_without_data_loss() -> None:
    from app.modules.resume.schemas import JDSyncMode
    from app.modules.resume.service import apply_jd_rewrite

    existing = "- Line A kept.\n- Managed Microsoft 365.\n- Line C kept."
    new_text, in_place = apply_jd_rewrite(
        existing, "Managed Microsoft 365.", "Governed Microsoft 365 tenant.", JDSyncMode.REPLACE
    )
    assert in_place is True
    assert new_text == "- Line A kept.\n- Governed Microsoft 365 tenant.\n- Line C kept."

    appended, in_place = apply_jd_rewrite(
        existing, "not present", "- New JD-aligned bullet.", JDSyncMode.APPEND
    )
    assert in_place is False
    assert appended.startswith(existing) and appended.endswith("- New JD-aligned bullet.")

    # Appending the same rewrite twice must not duplicate it
    again, _ = apply_jd_rewrite(appended, "x", "- New JD-aligned bullet.", JDSyncMode.APPEND)
    assert again == appended


async def test_p813_sync_suggestion_updates_experience_and_marks_synced(
    client: AsyncClient,
) -> None:
    from app.modules.resume.models import ResumeJDMatch, ResumeJDSuggestion

    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="sync@careeros.ai",
        full_name="Trần Mạnh Hùng",
        user_class="it_manager",
        is_active=True,
    )
    match_row = ResumeJDMatch(
        id=uuid.uuid4(),
        user_id=user_id,
        resume_id=uuid.uuid4(),
        job_description="JD text",
        language="vi",
        match_score=80,
        summary="ok",
        matched_keywords=[],
        missing_keywords=[],
        model_used="gpt",
        latency_ms=10,
    )
    experience = _make_experience(user_id, "- Managed Microsoft 365.\n- Other bullet.")
    suggestion = ResumeJDSuggestion(
        id=uuid.uuid4(),
        match_id=match_row.id,
        user_id=user_id,
        sort_order=0,
        section="Kinh nghiệm làm việc",
        current_excerpt="Managed Microsoft 365.",
        suggested_rewrite="Governed Microsoft 365 tenant with ITIL v4 change control.",
        reason="Align with ITIL keyword.",
        sync_status="unsynced",
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[user, match_row, suggestion, experience])
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=MagicMock(),
        ai_gateway=MagicMock(),
    )

    resp = await client.post(
        f"/api/v1/resume/jd-matches/{match_row.id}/suggestions/{suggestion.id}/sync",
        headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
        json={
            "target_section": "experience",
            "target_item_id": str(experience.id),
            "mode": "replace",
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()["data"]
    assert body["replaced_excerpt"] is True
    assert body["target_label"] == "IT Specialist @ ECCO Vietnam"
    assert body["suggestion"]["sync_status"] == "synced"
    assert experience.description == (
        "- Governed Microsoft 365 tenant with ITIL v4 change control.\n- Other bullet."
    )
    assert suggestion.sync_mode == "replace" and suggestion.synced_at is not None


async def test_p813_sync_experience_requires_target_item(client: AsyncClient) -> None:
    from app.modules.resume.models import ResumeJDMatch, ResumeJDSuggestion

    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="sync2@careeros.ai",
        full_name="Test User",
        user_class="engineer",
        is_active=True,
    )
    match_row = ResumeJDMatch(
        id=uuid.uuid4(),
        user_id=user_id,
        resume_id=uuid.uuid4(),
        job_description="JD",
        language="en",
        match_score=50,
        summary="ok",
        model_used="gpt",
        latency_ms=1,
    )
    suggestion = ResumeJDSuggestion(
        id=uuid.uuid4(),
        match_id=match_row.id,
        user_id=user_id,
        sort_order=0,
        section="Experience",
        current_excerpt="abc def",
        suggested_rewrite="rewritten text here",
        reason="because",
        sync_status="unsynced",
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[user, match_row, suggestion])
    mock_db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=MagicMock(),
        ai_gateway=MagicMock(),
    )

    resp = await client.post(
        f"/api/v1/resume/jd-matches/{match_row.id}/suggestions/{suggestion.id}/sync",
        headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
        json={"target_section": "experience", "mode": "append"},
    )
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "JD_SYNC_TARGET_REQUIRED"
    mock_db.commit.assert_not_awaited()
