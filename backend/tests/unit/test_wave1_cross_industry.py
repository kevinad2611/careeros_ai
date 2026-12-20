"""Wave 1 Cross-Industry Career Domain tests (7 personas, L4->L3, immutability, onboarding)."""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext
from app.modules.auth.models import User
from app.modules.auth.schemas import RegisterRequest
from app.modules.career_domain.models import CareerOccupation
from app.modules.career_domain.schemas import (
    CreateOccupationDraftRequest,
    UpdateOccupationDraftRequest,
    UpsertUserPositionRequest,
)
from app.modules.career_domain.seed_data import DRAFT_OCCUPATION_CONFIGS
from app.modules.career_domain.service import CareerDomainService
from app.modules.taxonomy.models import TaxonomyNode

REQUIRED_7_PERSONAS = {
    "general-laborer",
    "ot-technician",
    "sales-executive",
    "registered-nurse",
    "school-teacher",
    "culinary-chef",
    "student-entry",
}


def _admin_ctx() -> AdminContext:
    return AdminContext(
        user=User(id=uuid.uuid4(), email="admin@careeros.ai", full_name="Admin", is_active=True),
        roles=frozenset({"product_admin"}),
        permissions=frozenset({"master_data:read", "master_data:write"}),
    )


def test_w1_all_7_cross_industry_personas_exist_as_unverified_drafts() -> None:
    """All 7 required test personas exist, are strictly draft/unverified, and never force GitHub."""
    codes = {cfg["code"] for cfg in DRAFT_OCCUPATION_CONFIGS}
    assert REQUIRED_7_PERSONAS.issubset(codes)
    for cfg in DRAFT_OCCUPATION_CONFIGS:
        assert cfg["status"] == "draft"
        assert cfg["verification_status"] == "unverified"
        if cfg["code"] in REQUIRED_7_PERSONAS:
            assert cfg["profile_config_json"]["show_github"] is False
            assert cfg["rubric_config_json"]["use_ats_as_primary"] is False


def test_w1_register_allows_goal_intent_without_mandatory_industry() -> None:
    """Wave 1 UX: Users can register with career_goal_intent='exploring' and no industry code."""
    req = RegisterRequest(
        email="student@careeros.ai",
        password="Password123",
        full_name="Nguyễn Văn A",
        career_goal_intent="exploring",
    )
    assert req.career_goal_intent == "exploring"
    assert req.industry_group_code is None


@pytest.mark.asyncio
async def test_w1_create_occupation_rejects_non_l3_specialization() -> None:
    """L4 occupations MUST only link to L3 specializations (reject L1/L2)."""
    l2_node_id = uuid.uuid4()
    l2_node = TaxonomyNode(
        id=l2_node_id,
        level=2,
        code="it-software",
        name_vi="CNTT",
        name_en="IT",
    )
    db = MagicMock()
    db.scalar = AsyncMock(return_value=None)
    scalars_res = MagicMock()
    scalars_res.all.return_value = [l2_node]
    db.scalars = AsyncMock(return_value=scalars_res)

    with pytest.raises(AppException) as exc_info:
        await CareerDomainService.create_occupation_draft(
            db,
            _admin_ctx(),
            CreateOccupationDraftRequest(
                code="test-nurse",
                name_vi="Điều dưỡng thử nghiệm",
                name_en="Test Nurse",
                specialization_node_ids=[l2_node_id],
                reason="Test L3 enforcement rule",
            ),
        )
    assert exc_info.value.code == "OCCUPATION_L3_LINK_REQUIRED"
    assert exc_info.value.status_code == 422


@pytest.mark.asyncio
async def test_w1_published_occupation_is_immutable_and_optimistic_lock_enforced() -> None:
    """Published occupations cannot be edited directly; draft edits enforce version lock."""
    now = datetime.now(UTC)
    published_occ = CareerOccupation(
        id=uuid.uuid4(),
        code="registered-nurse",
        name_vi="Điều dưỡng viên",
        name_en="Registered Nurse",
        status="published",
        verification_status="verified",
        version=2,
        is_regulated=True,
        created_at=now,
        updated_at=now,
    )
    db_pub = MagicMock()
    db_pub.scalar = AsyncMock(return_value=published_occ)

    with pytest.raises(AppException) as exc_pub:
        await CareerDomainService.update_occupation_draft(
            db_pub,
            _admin_ctx(),
            published_occ.id,
            UpdateOccupationDraftRequest(version=2, name_vi="Sửa trái phép", reason="Try edit"),
        )
    assert exc_pub.value.code == "PUBLISHED_OCCUPATION_IMMUTABLE"
    assert exc_pub.value.status_code == 409

    draft_occ = CareerOccupation(
        id=uuid.uuid4(),
        code="culinary-chef",
        name_vi="Đầu bếp",
        name_en="Chef",
        status="draft",
        verification_status="unverified",
        version=3,
        is_regulated=True,
        created_at=now,
        updated_at=now,
    )
    db_draft = MagicMock()
    db_draft.scalar = AsyncMock(return_value=draft_occ)

    with pytest.raises(AppException) as exc_ver:
        await CareerDomainService.update_occupation_draft(
            db_draft,
            _admin_ctx(),
            draft_occ.id,
            UpdateOccupationDraftRequest(
                version=1, name_vi="Đầu bếp chính", reason="Stale version"
            ),
        )
    assert exc_ver.value.code == "OCCUPATION_VERSION_CONFLICT"
    assert exc_ver.value.status_code == 409


@pytest.mark.asyncio
async def test_w1_upsert_user_position_preserves_career_switch_history() -> None:
    """Switching occupation archives prior current position without deleting history."""
    user = User(id=uuid.uuid4(), email="switch@careeros.ai", full_name="Switcher", is_active=True)
    db = MagicMock()
    db.execute = AsyncMock()
    db.add = MagicMock()
    db.scalar = AsyncMock(return_value=None)
    db.commit = AsyncMock()

    pos = await CareerDomainService.upsert_user_position(
        db,
        user,
        UpsertUserPositionRequest(
            career_goal_intent="switch_career",
            custom_title="Kỹ thuật viên OT",
            employment_status="employed",
            education_status="vocational",
        ),
    )
    assert pos.is_current is True
    assert pos.education_status == "vocational"
    assert db.execute.await_count == 1  # archived previous current row(s)
    assert db.commit.await_count == 1


async def test_standardized_job_role_admin_crud_and_audit() -> None:
    """Admin can create and list standardized job roles with RBAC audit logging."""
    from types import SimpleNamespace
    from unittest.mock import patch

    from app.modules.career_domain.schemas import CreateJobRoleRequest

    db = MagicMock()
    db.scalar = AsyncMock(return_value=None)
    db.scalars = AsyncMock(return_value=MagicMock(all=MagicMock(return_value=[])))
    db.execute = AsyncMock(return_value=MagicMock(all=MagicMock(return_value=[])))
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()

    admin_user = SimpleNamespace(id=uuid.uuid4(), email="admin@careeros.ai")
    ctx = SimpleNamespace(user=admin_user, roles=["super_admin"])

    with patch(
        "app.modules.career_domain.service.record_admin_audit",
        new=AsyncMock(),
    ) as audit_spy:
        created = await CareerDomainService.create_job_role(
            db,
            ctx,
            CreateJobRoleRequest(
                code="cloud-architect-vn",
                name_vi="Kiến trúc sư Đám mây",
                name_en="Cloud Architect",
                career_track="ic",
                occupation_codes=["it-manager-director"],
                reason="Standardize cloud architecture role for L4 catalog",
            ),
        )

    assert created.code == "cloud-architect-vn"
    assert created.name_vi == "Kiến trúc sư Đám mây"
    assert created.career_track == "ic"
    audit_spy.assert_awaited_once()
    assert db.commit.await_count == 1
