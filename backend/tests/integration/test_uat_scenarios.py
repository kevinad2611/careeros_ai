import io
import json
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest
from docx import Document
from httpx import AsyncClient

from app.core.config import get_settings
from app.core.database import get_db
from app.main import app
from app.modules.ai_gateway.providers.base import BaseAIProvider
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.auth.models import User
from app.modules.auth.schemas import UserClass
from app.modules.career.router import ai_career_rate_limit, get_career_service
from app.modules.career.service import CareerService
from app.modules.portfolio.router import ai_portfolio_rate_limit, get_portfolio_service
from app.modules.portfolio.service import PortfolioService
from app.modules.profile.schemas import ProfileResponse, SkillItem, SkillProficiency
from app.modules.resume.models import Resume
from app.modules.resume.router import ai_resume_rate_limit, get_resume_service
from app.modules.resume.service import ResumeService
from app.modules.subscription.gateways.vnpay import sign_vnpay_params
from app.modules.subscription.models import Payment, Subscription
from app.modules.subscription.quota import require_ai_quota


def _make_jwt(subject: str) -> str:
    settings = get_settings()
    return jwt.encode(
        {
            "sub": subject,
            "email": "uat@careeros.ai",
            "exp": datetime.now(UTC) + timedelta(hours=1),
        },
        settings.supabase_jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


class StaticProvider(BaseAIProvider):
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
            prompt_tokens=400,
            completion_tokens=500,
            latency_ms=950,
        )


def _gateway_with(payload: dict[str, object]) -> AIGatewayService:
    return AIGatewayService(
        providers={
            AIProviderName.OPENAI: StaticProvider(AIProviderName.OPENAI, payload),
            AIProviderName.ANTHROPIC: StaticProvider(AIProviderName.ANTHROPIC, payload),
            AIProviderName.GOOGLE: StaticProvider(AIProviderName.GOOGLE, payload),
            AIProviderName.OLLAMA: StaticProvider(AIProviderName.OLLAMA, payload),
        }
    )


@pytest.fixture(autouse=True)
def reset_overrides():
    async def noop() -> None:
        return None

    app.dependency_overrides[ai_resume_rate_limit] = noop
    app.dependency_overrides[ai_career_rate_limit] = noop
    app.dependency_overrides[ai_portfolio_rate_limit] = noop
    yield
    app.dependency_overrides.clear()


async def test_uat01_resume_upload_and_ai_ats_analysis(client: AsyncClient) -> None:
    user_id, sub_uid = uuid.uuid4(), uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=sub_uid,
        email="uat01@careeros.ai",
        full_name="OT Engineer UAT",
        user_class="ot_engineer",
        is_active=True,
    )
    buf = io.BytesIO()
    doc = Document()
    doc.add_paragraph("OT Engineer with 5 years SCADA, PLC, IEC 62443, and Modbus TCP experience.")
    doc.save(buf)

    storage = MagicMock()
    storage.upload_bytes.return_value = "https://cdn.careeros.ai/resumes/ot.docx"

    ats_payload = {
        "ats_score": 82,
        "score_breakdown": {"keywords": 80, "formatting": 88, "impact": 76, "completeness": 84},
        "summary": "Experienced OT Engineer skilled in SCADA/PLC and industrial security.",
        "extracted_skills": ["SCADA", "PLC", "IEC 62443", "Modbus TCP"],
        "strengths": ["Clear OT domain keywords", "Clean layout", "Solid 5y experience"],
        "weaknesses": ["Missing Purdue segmentation", "No SIEM tooling", "Low metrics"],
        "recommendations": [
            {"priority": "high", "section": "experience", "suggestion": "Quantify plant uptime."},
            {"priority": "medium", "section": "skills", "suggestion": "Add OT firewalling skills."},
            {"priority": "low", "section": "certifications", "suggestion": "List IEC 62443 track."},
        ],
    }

    resume_obj = Resume(
        id=uuid.uuid4(),
        user_id=user_id,
        file_name="ot_cv.docx",
        file_url="https://cdn.careeros.ai/resumes/ot.docx",
        r2_object_key="resumes/ot.docx",
        mime_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        file_size_bytes=len(buf.getvalue()),
        parsed_text="OT Engineer with 5 years SCADA, PLC, IEC 62443, and Modbus TCP experience.",
        parsed_sections={"experience": "present", "skills": "present"},
        parse_status="parsed",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, user, resume_obj])
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()

    async def allow_quota() -> None:
        return None

    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[require_ai_quota] = allow_quota
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        storage_client=storage,
        ai_gateway=_gateway_with(ats_payload),
    )

    token = _make_jwt(str(sub_uid))
    upload_res = await client.post(
        "/api/v1/resume/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("ot_cv.docx", buf.getvalue(), "application/octet-stream")},
    )
    assert upload_res.status_code == 201

    analyze_res = await client.post(
        "/api/v1/resume/analyze",
        headers={"Authorization": f"Bearer {token}"},
        json={"resume_id": str(resume_obj.id), "target_role": "OT/ICS Security Architect"},
    )
    assert analyze_res.status_code == 200
    assert analyze_res.json()["data"]["ats_score"] == 82
    assert analyze_res.json()["data"]["latency_ms"] < 10000


async def test_uat02_career_roadmap_12_actions(client: AsyncClient) -> None:
    user_id, sub_uid = uuid.uuid4(), uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=sub_uid,
        email="uat02@careeros.ai",
        full_name="DA UAT",
        user_class="data_analyst",
        is_active=True,
    )
    quarters = ["Q1"] * 3 + ["Q2"] * 3 + ["Q3"] * 3 + ["Q4"] * 3
    roadmap_payload = {
        "roadmap": [
            {
                "month": i + 1,
                "quarter": quarters[i],
                "title": f"Analytics Engineering Step {i + 1}",
                "action": f"Implement dbt & warehouse modeling step #{i + 1} with tests.",
                "deliverable": f"dbt-model-sprint-{i + 1}",
                "completed": False,
            }
            for i in range(12)
        ],
        "certification_suggestions": [
            {
                "name": "Microsoft PL-300",
                "issuer": "Microsoft",
                "priority": "high",
                "reason": "BI mastery.",
            },
            {
                "name": "dbt Certification",
                "issuer": "dbt Labs",
                "priority": "high",
                "reason": "ELT modeling.",
            },
        ],
    }

    db = MagicMock()
    db.scalar = AsyncMock(return_value=user)
    db.execute = AsyncMock(return_value=MagicMock(rowcount=0))
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    mock_store = MagicMock()
    mock_store.search_role_benchmarks = AsyncMock(return_value=[])

    async def allow_quota() -> None:
        return None

    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[require_ai_quota] = allow_quota
    app.dependency_overrides[get_career_service] = lambda: CareerService(
        ai_gateway=_gateway_with(roadmap_payload),
        benchmark_store=mock_store,
    )

    profile = ProfileResponse(
        full_name="DA UAT",
        user_class=UserClass.DATA_ANALYST,
        skills=[SkillItem(name="SQL", proficiency=SkillProficiency.ADVANCED)],
        completeness_score=80,
    )
    with patch(
        "app.modules.career.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=profile),
    ):
        resp = await client.post(
            "/api/v1/career/roadmap",
            headers={"Authorization": f"Bearer {_make_jwt(str(sub_uid))}"},
            json={"current_role": "Data Analyst", "target_role": "Senior Analytics Engineer"},
        )
    assert resp.status_code == 200
    assert len(resp.json()["data"]["roadmap"]) >= 12


async def test_uat03_portfolio_generation_and_assets(client: AsyncClient) -> None:
    user_id, sub_uid = uuid.uuid4(), uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=sub_uid,
        email="uat03@careeros.ai",
        full_name="Manager UAT",
        user_class="it_manager",
        is_active=True,
    )
    portfolio_payload = {
        "hero_title": "IT & Engineering Manager",
        "hero_subtitle": "Scaling reliable cloud engineering organizations.",
        "about": "10 years leading high-performing infrastructure and software delivery teams.",
        "core_skills": ["IT Governance", "Cloud FinOps", "ISO 27001"],
        "highlights": [
            {"metric": "45+", "label": "Engineers Led"},
            {"metric": "99.98%", "label": "Service SLA"},
        ],
        "projects": [
            {
                "name": "Enterprise FinOps Program",
                "role": "IT Manager",
                "summary": "Optimized multi-cloud spend and governance controls.",
                "impact": "Saved 28% annual cloud spend.",
                "technologies": ["AWS", "FinOps", "Terraform"],
            },
            {
                "name": "ISO 27001 Certification",
                "role": "Program Lead",
                "summary": "Delivered security compliance across 4 business units.",
                "impact": "Passed audit with zero major non-conformities.",
                "technologies": ["ISO 27001", "SIEM"],
            },
        ],
        "call_to_action": "Connect for Engineering Leadership opportunities.",
    }

    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, None, None, None])
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()

    storage = MagicMock()
    storage.upload_bytes.side_effect = [
        "https://cdn.careeros.ai/portfolios/mgr/portfolio.pdf",
        "https://cdn.careeros.ai/portfolios/mgr/qr.png",
    ]

    async def allow_quota() -> None:
        return None

    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[require_ai_quota] = allow_quota
    app.dependency_overrides[get_portfolio_service] = lambda: PortfolioService(
        ai_gateway=_gateway_with(portfolio_payload),
        storage_client=storage,
    )

    profile = ProfileResponse(
        full_name="Manager UAT",
        user_class=UserClass.IT_MANAGER,
        skills=[SkillItem(name="FinOps", proficiency=SkillProficiency.EXPERT)],
        completeness_score=90,
    )
    with patch(
        "app.modules.portfolio.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=profile),
    ):
        resp = await client.post(
            "/api/v1/portfolio/generate",
            headers={"Authorization": f"Bearer {_make_jwt(str(sub_uid))}"},
            json={"template": "manager", "slug": "manager-uat"},
        )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["portfolio_url"].endswith("/p/manager-uat")
    assert data["pdf_url"].endswith(".pdf")
    assert data["qr_url"].endswith(".png")


async def test_uat04_free_quota_402_then_vnpay_upgrade_unlocks_premium(
    client: AsyncClient,
) -> None:
    user_id, sub_uid = uuid.uuid4(), uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=sub_uid,
        email="uat04@careeros.ai",
        full_name="Free User UAT",
        user_class="it_support",
        is_active=True,
    )
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="free",
        status="active",
        ai_quota_limit=5,
        started_at=datetime.now(UTC),
    )

    # Step 1: Free user at 5/5 -> AI endpoint blocked with HTTP 402
    db_quota = MagicMock()
    db_quota.scalar = AsyncMock(side_effect=[user, sub, 5])
    app.dependency_overrides[get_db] = lambda: db_quota
    token = _make_jwt(str(sub_uid))

    blocked_resp = await client.post(
        "/api/v1/career/roadmap",
        headers={"Authorization": f"Bearer {token}"},
        json={"current_role": "IT Support", "target_role": "Cloud Security Engineer"},
    )
    assert blocked_resp.status_code == 402
    assert blocked_resp.json()["error"]["code"] == "AI_QUOTA_EXCEEDED"

    # Step 2: VNPay webhook upgrades subscription to Premium (unlimited)
    payment = Payment(
        id=uuid.uuid4(),
        user_id=user_id,
        subscription_id=sub.id,
        gateway="vnpay",
        idempotency_key="vnpay_uat04",
        amount=99000,
        currency="VND",
        status="pending",
        retry_count=0,
        raw_payload={},
    )
    db_webhook = MagicMock()
    db_webhook.scalar = AsyncMock(side_effect=[payment, sub])
    db_webhook.add = MagicMock()
    db_webhook.flush = AsyncMock()
    db_webhook.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db_webhook

    settings = get_settings()
    secret = settings.vnpay_hash_secret or "dev_vnpay_secret"
    params = {
        "vnp_TxnRef": "vnpay_uat04",
        "vnp_TransactionNo": "VNP_UAT04_999",
        "vnp_Amount": str(99000 * 100),
        "vnp_ResponseCode": "00",
    }
    params["vnp_SecureHash"] = sign_vnpay_params(params, secret)
    webhook_resp = await client.post("/api/v1/subscription/webhook/vnpay", json=params)
    assert webhook_resp.status_code == 200
    assert sub.plan == "premium"
    assert sub.ai_quota_limit is None
