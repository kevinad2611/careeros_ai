import json
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest
from httpx import AsyncClient

from app.core.config import get_settings
from app.core.database import get_db
from app.main import app
from app.modules.ai_gateway.providers.base import BaseAIProvider
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.auth.models import User
from app.modules.auth.schemas import UserClass
from app.modules.career.models import CareerRoadmap
from app.modules.career.router import ai_career_rate_limit, get_career_service
from app.modules.career.service import CareerService
from app.modules.profile.schemas import ProfileResponse, SkillItem, SkillProficiency
from app.modules.subscription.quota import require_ai_quota


def _make_jwt(subject: str) -> str:
    settings = get_settings()
    return jwt.encode(
        {
            "sub": subject,
            "email": "career@careeros.ai",
            "exp": datetime.now(UTC) + timedelta(hours=1),
        },
        settings.supabase_jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def _twelve_milestones() -> list[dict[str, object]]:
    quarters = ["Q1", "Q1", "Q1", "Q2", "Q2", "Q2", "Q3", "Q3", "Q3", "Q4", "Q4", "Q4"]
    return [
        {
            "month": idx + 1,
            "quarter": quarters[idx],
            "title": f"Month {idx + 1} Security Engineering Milestone",
            "action": (
                f"Complete hands-on lab and implementation module #{idx + 1} for Cloud Security."
            ),
            "deliverable": f"GitHub lab repository module-{idx + 1}",
            "completed": False,
        }
        for idx in range(12)
    ]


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
            prompt_tokens=600,
            completion_tokens=900,
            latency_ms=1500,
        )


def _sample_profile() -> ProfileResponse:
    return ProfileResponse(
        full_name="Nguyen Van A",
        user_class=UserClass.IT_SUPPORT,
        current_role="IT Support",
        target_role="Cloud Security Engineer",
        skills=[SkillItem(name="Linux", proficiency=SkillProficiency.ADVANCED)],
        completeness_score=70,
    )


@pytest.fixture(autouse=True)
def reset_overrides():
    async def noop_rl() -> None:
        return None

    app.dependency_overrides[ai_career_rate_limit] = noop_rl
    app.dependency_overrides[require_ai_quota] = noop_rl
    yield
    app.dependency_overrides.clear()


async def test_fr016_and_fr018_generate_12_month_roadmap_with_min_12_actions(
    client: AsyncClient,
) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="career@careeros.ai",
        full_name="Nguyen Van A",
        user_class="it_support",
        is_active=True,
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=user)
    mock_db.execute = AsyncMock(return_value=MagicMock(rowcount=1))
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    roadmap_payload = {
        "roadmap": _twelve_milestones(),
        "certification_suggestions": [
            {
                "name": "CompTIA Security+",
                "issuer": "CompTIA",
                "target_quarter": "Q1",
                "priority": "high",
                "reason": "Builds core security fundamentals for IT Support transition.",
            },
            {
                "name": "AWS Certified Solutions Architect - Associate",
                "issuer": "AWS",
                "target_quarter": "Q2",
                "priority": "high",
                "reason": "Required cloud foundation prior to AWS Security Specialty.",
            },
        ],
    }
    provider = FakeProvider(AIProviderName.OPENAI, roadmap_payload)
    gateway = AIGatewayService(
        providers={
            AIProviderName.OPENAI: provider,
            AIProviderName.ANTHROPIC: provider,
            AIProviderName.GOOGLE: provider,
            AIProviderName.OLLAMA: provider,
        }
    )
    mock_store = MagicMock()
    mock_store.search_role_benchmarks = AsyncMock(return_value=[])

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_career_service] = lambda: CareerService(
        ai_gateway=gateway,
        benchmark_store=mock_store,
    )

    with patch(
        "app.modules.career.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=_sample_profile()),
    ):
        token = _make_jwt(str(supabase_uid))
        resp = await client.post(
            "/api/v1/career/roadmap",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "current_role": "IT Support",
                "target_role": "Cloud Security Engineer",
            },
        )

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["duration_months"] == 12
    assert len(data["roadmap"]) >= 12
    assert len(data["certification_suggestions"]) >= 2


async def test_fr016_validator_rejects_roadmap_with_fewer_than_12_actions(
    client: AsyncClient,
) -> None:
    supabase_uid = uuid.uuid4()
    user = User(
        id=uuid.uuid4(),
        supabase_uid=supabase_uid,
        email="career@careeros.ai",
        full_name="Test",
        user_class="engineer",
        is_active=True,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=user)
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()

    short_payload = {
        "roadmap": _twelve_milestones()[:5],  # Invalid: fewer than 12 actions!
        "certification_suggestions": [
            {"name": "AWS SAA", "issuer": "AWS", "priority": "high", "reason": "Core cloud."},
            {"name": "CKA", "issuer": "CNCF", "priority": "medium", "reason": "Containers."},
        ],
    }
    provider = FakeProvider(AIProviderName.OPENAI, short_payload)
    gateway = AIGatewayService(
        providers={
            AIProviderName.OPENAI: provider,
            AIProviderName.ANTHROPIC: provider,
            AIProviderName.GOOGLE: provider,
            AIProviderName.OLLAMA: provider,
        }
    )
    mock_store = MagicMock()
    mock_store.search_role_benchmarks = AsyncMock(return_value=[])

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_career_service] = lambda: CareerService(
        ai_gateway=gateway,
        benchmark_store=mock_store,
    )

    with patch(
        "app.modules.career.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=_sample_profile()),
    ):
        token = _make_jwt(str(supabase_uid))
        resp = await client.post(
            "/api/v1/career/roadmap",
            headers={"Authorization": f"Bearer {token}"},
            json={"current_role": "IT Support", "target_role": "Cloud Security Engineer"},
        )

    assert resp.status_code == 503
    assert resp.json()["error"]["code"] == "AI_SERVICE_UNAVAILABLE"


async def test_fr017_skill_gap_uses_gemini_route_and_toggles_milestone(
    client: AsyncClient,
) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    roadmap_id = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="career@careeros.ai",
        full_name="Nguyen Van A",
        user_class="it_support",
        is_active=True,
    )
    roadmap_row = CareerRoadmap(
        id=roadmap_id,
        user_id=user_id,
        current_role="IT Support",
        target_role="Cloud Security Engineer",
        duration_months=12,
        roadmap=_twelve_milestones(),
        certification_suggestions=[],
        model_used="gpt-5",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    mock_db = MagicMock()
    # 1: get_user (skill-gap), 2: quota sub lookup (None=free), 3: quota usage count (0),
    # 4: active_roadmap_id lookup (roadmap_id), 5: get_user (toggle), 6: roadmap_row (toggle)
    mock_db.scalar = AsyncMock(side_effect=[user, None, 0, roadmap_id, user, roadmap_row])
    mock_db.execute = AsyncMock(return_value=MagicMock(rowcount=1))
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    gap_payload = {
        "readiness_score": 62,
        "matched_skills": ["Linux", "TCP/IP"],
        "missing_skills": [
            {
                "skill": "AWS IAM & Security Hub",
                "current_level": "none",
                "required_level": "advanced",
                "priority": "high",
                "recommended_action": "Build multi-account IAM least-privilege Terraform lab.",
            }
        ],
        "certification_suggestions": [
            {
                "name": "AWS Security Specialty",
                "issuer": "AWS",
                "target_quarter": "Q4",
                "priority": "high",
                "reason": "Validates cloud security architecture mastery.",
            },
            {
                "name": "CompTIA Security+",
                "issuer": "CompTIA",
                "target_quarter": "Q1",
                "priority": "high",
                "reason": "Baseline security credential.",
            },
        ],
    }
    gemini_provider = FakeProvider(AIProviderName.GOOGLE, gap_payload)
    gateway = AIGatewayService(
        providers={
            AIProviderName.OPENAI: gemini_provider,
            AIProviderName.ANTHROPIC: gemini_provider,
            AIProviderName.GOOGLE: gemini_provider,
            AIProviderName.OLLAMA: gemini_provider,
        }
    )
    mock_store = MagicMock()
    mock_store.search_role_benchmarks = AsyncMock(return_value=[])

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_career_service] = lambda: CareerService(
        ai_gateway=gateway,
        benchmark_store=mock_store,
    )

    with patch(
        "app.modules.career.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=_sample_profile()),
    ):
        token = _make_jwt(str(supabase_uid))
        gap_resp = await client.post(
            "/api/v1/career/skill-gap",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "current_role": "IT Support",
                "target_role": "Cloud Security Engineer",
                "current_skills": ["Linux", "TCP/IP"],
            },
        )
        assert gap_resp.status_code == 200
        gap_data = gap_resp.json()["data"]
        assert gap_data["readiness_score"] == 62
        assert len(gap_data["missing_skills"]) == 1

        toggle_resp = await client.patch(
            f"/api/v1/career/roadmap/{roadmap_id}/milestones",
            headers={"Authorization": f"Bearer {token}"},
            json={"index": 0, "completed": True},
        )
        assert toggle_resp.status_code == 200
        assert toggle_resp.json()["data"]["roadmap"][0]["completed"] is True


async def test_career_roadmap_accepts_3level_taxonomy_and_rejects_mismatch_422(
    client: AsyncClient,
) -> None:
    token = _make_jwt(str(uuid.uuid4()))
    bad_resp = await client.post(
        "/api/v1/career/roadmap",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "current_role": "SEO Specialist",
            "target_role": "Digital Marketing Manager",
            "industry_group_code": "tech-data",
            "industry_sector_code": "marketing-digital-media",
        },
    )
    assert bad_resp.status_code == 422
    assert bad_resp.json()["error"]["code"] == "VALIDATION_ERROR"

    from app.modules.career.schemas import CareerRoadmapRequest

    valid_req = CareerRoadmapRequest(
        current_role="SEO Specialist",
        target_role="Digital Marketing Manager",
        industry_group_code="business-marketing-supply-chain",
        industry_sector_code="marketing-digital-media",
        specialization_code="digital-marketing",
    )
    assert valid_req.specialization_code == "digital-marketing"


async def test_draft_milestone_deliverable_returns_structured_markdown(
    client: AsyncClient,
) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    roadmap_id = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="career@careeros.ai",
        full_name="Trần Mạnh Hùng",
        user_class="it_manager",
        is_active=True,
    )
    roadmap_row = CareerRoadmap(
        id=roadmap_id,
        user_id=user_id,
        current_role="IT Specialist",
        target_role="IT Manager",
        duration_months=12,
        roadmap=_twelve_milestones(),
        certification_suggestions=[],
        model_used="gemini",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[user, roadmap_row])
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    draft_payload = {
        "document_title": "Mô hình Dự toán Ngân sách CNTT 3 năm",
        "executive_summary": (
            "Khung dự toán CAPEX và OPEX giúp Trưởng phòng CNTT lập kế hoạch chi phí."
        ),
        "sections": [
            {
                "heading": "1. Phân nhóm chi phí CAPEX & OPEX",
                "content": "Liệt kê thiết bị hạ tầng, bản quyền Microsoft 365 và chi phí bảo trì.",
            },
            {
                "heading": "2. Giả định tăng trưởng & dự phòng",
                "content": "Sử dụng mức dự phòng [Điền % thực tế] cho thiết bị nhà máy.",
            },
            {
                "heading": "3. Quy trình phê duyệt ngân sách",
                "content": "Trình Ban Giám đốc trước quý 4 hàng năm kèm chỉ số ROI.",
            },
        ],
        "action_checklist": [
            "Thu thập hóa đơn bản quyền và hợp đồng bảo trì 12 tháng gần nhất",
            "Phân tách chi phí vận hành văn phòng và hệ thống OT nhà máy",
            "Hoàn thiện bảng tính Excel dự toán 3 năm để trình duyệt",
        ],
    }
    provider = FakeProvider(AIProviderName.OPENAI, draft_payload)
    gateway = AIGatewayService(
        providers={
            AIProviderName.OPENAI: provider,
            AIProviderName.ANTHROPIC: provider,
            AIProviderName.GOOGLE: provider,
            AIProviderName.OLLAMA: provider,
        }
    )
    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_career_service] = lambda: CareerService(
        ai_gateway=gateway,
    )

    with patch(
        "app.modules.career.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=_sample_profile()),
    ):
        resp = await client.post(
            f"/api/v1/career/roadmap/{roadmap_id}/draft-deliverable",
            headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
            json={"index": 0, "language": "vi"},
        )

    assert resp.status_code == 200
    body = resp.json()["data"]
    assert body["milestone_index"] == 0
    assert body["language"] == "vi"
    assert len(body["sections"]) == 3
    assert "# Mô hình Dự toán Ngân sách CNTT 3 năm" in body["markdown_content"]


async def test_single_active_roadmap_overwrites_previous_roadmap_and_skill_gap(
    client: AsyncClient,
) -> None:
    """Creating a new roadmap must atomically overwrite prior roadmaps and stale skill gaps."""
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="overwrite@careeros.ai",
        full_name="Trần Mạnh Hùng",
        user_class="it_manager",
        is_active=True,
    )

    executed_statements: list[str] = []

    async def capture_execute(stmt):  # type: ignore[no-untyped-def]
        executed_statements.append(str(stmt))
        return MagicMock(rowcount=1)

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=user)
    mock_db.execute = AsyncMock(side_effect=capture_execute)
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    roadmap_payload = {
        "roadmap": _twelve_milestones(),
        "certification_suggestions": [
            {
                "name": "CISM",
                "issuer": "ISACA",
                "target_quarter": "Q2",
                "priority": "high",
                "reason": "Executive security governance.",
            },
            {
                "name": "ITIL 4 Managing Professional",
                "issuer": "AXELOS",
                "target_quarter": "Q3",
                "priority": "medium",
                "reason": "Enterprise IT service management.",
            },
        ],
    }
    provider = FakeProvider(AIProviderName.OPENAI, roadmap_payload)
    gateway = AIGatewayService(
        providers={
            AIProviderName.OPENAI: provider,
            AIProviderName.ANTHROPIC: provider,
            AIProviderName.GOOGLE: provider,
            AIProviderName.OLLAMA: provider,
        }
    )
    mock_store = MagicMock()
    mock_store.search_role_benchmarks = AsyncMock(return_value=[])

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_career_service] = lambda: CareerService(
        ai_gateway=gateway,
        benchmark_store=mock_store,
    )

    with patch(
        "app.modules.career.service.ProfileService.get_full_profile",
        new=AsyncMock(return_value=_sample_profile()),
    ):
        resp = await client.post(
            "/api/v1/career/roadmap",
            headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
            json={
                "current_role": "IT Specialist",
                "target_role": "IT Director",
            },
        )

    assert resp.status_code == 200
    assert any("DELETE FROM skill_gaps" in s for s in executed_statements)
    assert any("DELETE FROM career_roadmaps" in s for s in executed_statements)
    # Only 1 CareerRoadmap row added (plus audit log / ai usage records)
    added_roadmaps = [
        call.args[0]
        for call in mock_db.add.call_args_list
        if isinstance(call.args[0], CareerRoadmap)
    ]
    assert len(added_roadmaps) == 1
    assert added_roadmaps[0].target_role == "IT Director"
