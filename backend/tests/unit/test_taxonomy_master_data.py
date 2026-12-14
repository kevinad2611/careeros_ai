import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext
from app.modules.auth.models import User
from app.modules.profile.taxonomy import CAREER_TAXONOMY_TREE
from app.modules.taxonomy.models import TaxonomyAlias, TaxonomyNode
from app.modules.taxonomy.schemas import (
    TaxonomyAliasCreateRequest,
    TaxonomyNodeCreateRequest,
    TaxonomyNodeUpdateRequest,
)
from app.modules.taxonomy.service import TaxonomyMasterService


def _make_admin_ctx() -> AdminContext:
    user = User(
        id=uuid.uuid4(),
        email="product@careeros.ai",
        full_name="Product Admin",
        is_active=True,
    )
    return AdminContext(
        user=user,
        roles=frozenset({"product_admin"}),
        permissions=frozenset({"master_data:read", "master_data:write"}),
    )


def test_canonical_taxonomy_counts_4_14_59_total_77() -> None:
    groups = len(CAREER_TAXONOMY_TREE)
    sectors = sum(len(g.sectors) for g in CAREER_TAXONOMY_TREE)
    specs = sum(len(s.specializations) for g in CAREER_TAXONOMY_TREE for s in g.sectors)
    assert groups == 4
    assert sectors == 14
    assert specs == 59
    assert groups + sectors + specs == 77


@pytest.mark.asyncio
async def test_create_l3_node_validates_parent_level_and_audits() -> None:
    now = datetime.now(UTC)
    parent_l2 = TaxonomyNode(
        id=uuid.uuid4(),
        code="it-software",
        level=2,
        parent_code="tech-data",
        name_vi="Công nghệ thông tin (IT) & Phần mềm",
        name_en="Information Technology (IT) & Software",
        legacy_user_class="engineer",
        sort_order=0,
        is_active=True,
        version=1,
        effective_at=now,
        created_at=now,
        updated_at=now,
    )
    ctx = _make_admin_ctx()
    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[None, None, parent_l2])

    created = await TaxonomyMasterService.create_node(
        db,
        actor=ctx,
        req=TaxonomyNodeCreateRequest(
            code="cloud-devops-sre",
            level=3,
            parent_code="it-software",
            name_vi="Cloud, DevOps & SRE",
            name_en="Cloud, DevOps & SRE",
            description_vi="Vận hành hạ tầng đám mây & tự động hóa CI/CD",
            description_en="Cloud infrastructure & CI/CD reliability engineering",
            legacy_user_class="engineer",
        ),
    )
    assert created.code == "cloud-devops-sre"
    assert created.level == 3
    assert created.parent_code == "it-software"
    assert created.version == 1
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_node_bumps_version_and_preserves_code() -> None:
    now = datetime.now(UTC)
    node = TaxonomyNode(
        id=uuid.uuid4(),
        code="systems-administration",
        level=3,
        parent_code="it-software",
        name_vi="Quản trị hệ thống",
        name_en="Systems Administration",
        legacy_user_class="it_support",
        sort_order=1,
        is_active=True,
        version=1,
        effective_at=now,
        created_at=now,
        updated_at=now,
    )
    ctx = _make_admin_ctx()
    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(return_value=node)
    empty_exec = MagicMock()
    empty_exec.all.return_value = []
    db.execute = AsyncMock(return_value=empty_exec)

    updated = await TaxonomyMasterService.update_node(
        db,
        actor=ctx,
        node_id=node.id,
        req=TaxonomyNodeUpdateRequest(
            name_vi="Quản trị hệ thống & Hạ tầng IT",
            is_active=False,
            reason="Hide from new signups while preserving existing profiles",
        ),
    )
    assert updated.code == "systems-administration"
    assert updated.version == 2
    assert updated.is_active is False
    assert updated.name_vi == "Quản trị hệ thống & Hạ tầng IT"


@pytest.mark.asyncio
async def test_delete_node_blocked_when_profiles_reference_it() -> None:
    now = datetime.now(UTC)
    node = TaxonomyNode(
        id=uuid.uuid4(),
        code="systems-administration",
        level=3,
        parent_code="it-software",
        name_vi="Quản trị hệ thống",
        name_en="Systems Administration",
        legacy_user_class="it_support",
        sort_order=1,
        is_active=True,
        version=1,
        effective_at=now,
        created_at=now,
        updated_at=now,
    )
    ctx = _make_admin_ctx()
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[node, 0])  # node found, 0 children
    exec_res = MagicMock()
    exec_res.all.return_value = [("systems-administration", 12)]
    empty_res = MagicMock()
    empty_res.all.return_value = []
    db.execute = AsyncMock(side_effect=[empty_res, empty_res, exec_res])

    with pytest.raises(AppException) as exc:
        await TaxonomyMasterService.delete_node(db, actor=ctx, node_id=node.id)
    assert exc.value.code == "TAXONOMY_IN_USE"
    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_delete_node_blocked_when_children_exist() -> None:
    now = datetime.now(UTC)
    node = TaxonomyNode(
        id=uuid.uuid4(),
        code="it-software",
        level=2,
        parent_code="tech-data",
        name_vi="IT & Phần mềm",
        name_en="IT & Software",
        legacy_user_class="engineer",
        sort_order=0,
        is_active=True,
        version=1,
        effective_at=now,
        created_at=now,
        updated_at=now,
    )
    ctx = _make_admin_ctx()
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[node, 4])  # 4 active children

    with pytest.raises(AppException) as exc:
        await TaxonomyMasterService.delete_node(db, actor=ctx, node_id=node.id)
    assert exc.value.code == "TAXONOMY_HAS_CHILDREN"
    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_duplicate_alias_rejected_with_409() -> None:
    now = datetime.now(UTC)
    target = TaxonomyNode(
        id=uuid.uuid4(),
        code="systems-administration",
        level=3,
        parent_code="it-software",
        name_vi="Quản trị hệ thống",
        name_en="Systems Administration",
        legacy_user_class="it_support",
        sort_order=1,
        is_active=True,
        version=1,
        effective_at=now,
        created_at=now,
        updated_at=now,
    )
    existing_alias = TaxonomyAlias(
        id=uuid.uuid4(),
        old_code="sysadmin",
        canonical_code="systems-administration",
        effective_at=now,
        created_at=now,
    )
    ctx = _make_admin_ctx()
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[target, existing_alias])

    with pytest.raises(AppException) as exc:
        await TaxonomyMasterService.create_alias(
            db,
            actor=ctx,
            req=TaxonomyAliasCreateRequest(
                old_code="sysadmin",
                canonical_code="systems-administration",
            ),
        )
    assert exc.value.code == "ALIAS_ALREADY_EXISTS"
    assert exc.value.status_code == 409
