"""Wave 2 Career Intelligence tests (DAG cycle prevention, immutability, regulatory rules)."""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext
from app.modules.auth.models import User
from app.modules.career_domain.models import CareerPathEdge, CareerPathVersion
from app.modules.career_domain.path_service import CareerPathService, has_promotion_cycle
from app.modules.career_domain.schemas import (
    CreateCareerPathEdgeRequest,
    CreateRegulatoryRuleRequest,
)


def _admin_ctx() -> AdminContext:
    return AdminContext(
        user=User(id=uuid.uuid4(), email="admin@careeros.ai", full_name="Admin", is_active=True),
        roles=frozenset({"product_admin"}),
        permissions=frozenset({"master_data:read", "master_data:write"}),
    )


def test_w2_dag_promotion_cycle_validator() -> None:
    """Promotion edges must be a DAG; lateral/pivot edges do not trigger promotion cycles."""
    assert has_promotion_cycle([("A", "B", "promotion"), ("B", "C", "promotion")]) is False
    assert (
        has_promotion_cycle(
            [("A", "B", "promotion"), ("B", "C", "promotion"), ("C", "A", "promotion")]
        )
        is True
    )
    assert (
        has_promotion_cycle([("A", "B", "promotion"), ("B", "A", "lateral")]) is False
    )


@pytest.mark.asyncio
async def test_w2_add_path_edge_blocks_promotion_cycle_and_published_path() -> None:
    """Published paths are immutable (409); promotion cycles are rejected (422)."""
    now = datetime.now(UTC)
    n1, n2 = uuid.uuid4(), uuid.uuid4()
    pub_ver = CareerPathVersion(
        id=uuid.uuid4(),
        occupation_id=uuid.uuid4(),
        version=1,
        status="published",
        created_at=now,
        updated_at=now,
    )
    db_pub = MagicMock()
    db_pub.scalar = AsyncMock(return_value=pub_ver)

    with pytest.raises(AppException) as exc_pub:
        await CareerPathService.add_path_edge(
            db_pub,
            _admin_ctx(),
            pub_ver.id,
            CreateCareerPathEdgeRequest(from_node_id=n1, to_node_id=n2, reason="Try edit"),
        )
    assert exc_pub.value.code == "PUBLISHED_PATH_IMMUTABLE"
    assert exc_pub.value.status_code == 409

    draft_ver = CareerPathVersion(
        id=uuid.uuid4(),
        occupation_id=uuid.uuid4(),
        version=2,
        status="draft",
        created_at=now,
        updated_at=now,
    )
    existing_edge = CareerPathEdge(
        id=uuid.uuid4(),
        path_version_id=draft_ver.id,
        from_node_id=n2,
        to_node_id=n1,
        edge_type="promotion",
        created_at=now,
    )
    db_cycle = MagicMock()
    db_cycle.scalar = AsyncMock(return_value=draft_ver)
    scalars_res = MagicMock()
    scalars_res.all.return_value = [existing_edge]
    db_cycle.scalars = AsyncMock(return_value=scalars_res)

    with pytest.raises(AppException) as exc_cyc:
        await CareerPathService.add_path_edge(
            db_cycle,
            _admin_ctx(),
            draft_ver.id,
            CreateCareerPathEdgeRequest(
                from_node_id=n1,
                to_node_id=n2,
                edge_type="promotion",
                reason="Creates A->B->A cycle",
            ),
        )
    assert exc_cyc.value.code == "PROMOTION_CYCLE_DETECTED"
    assert exc_cyc.value.status_code == 422


@pytest.mark.asyncio
async def test_w2_regulatory_rule_always_starts_unverified() -> None:
    """New regulatory rules MUST default to unverified until 2-person review."""
    db = MagicMock()
    db.add = MagicMock()
    db.commit = AsyncMock()
    rule = await CareerPathService.create_regulatory_rule(
        db,
        _admin_ctx(),
        CreateRegulatoryRuleRequest(
            occupation_id=uuid.uuid4(),
            jurisdiction="vn",
            license_name_vi="Giấy phép hành nghề điều dưỡng",
            license_name_en="Nursing Practice License",
            issuing_authority="Bộ Y tế",
            reason="Draft nursing licensing requirement",
        ),
    )
    assert rule.jurisdiction == "VN"
    assert rule.verification_status == "unverified"
