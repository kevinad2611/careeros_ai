import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest
from httpx import AsyncClient

from app.core.config import get_settings
from app.core.database import get_db
from app.main import app
from app.modules.admin.models import ConfigVersion, FeatureFlag, Role
from app.modules.admin.rbac import (
    DEFAULT_FEATURE_FLAGS,
    SYSTEM_PERMISSIONS,
    SYSTEM_ROLES,
    AdminContext,
    redact_sensitive_fields,
)
from app.modules.auth.models import User


def _make_jwt(supabase_uid: str) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": supabase_uid,
            "email": "test@careeros.ai",
            "aal": "aal2",
            "iat": int(now.timestamp()),
            "exp": now + timedelta(hours=1),
        },
        settings.supabase_jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def _make_user(email: str = "user@careeros.ai") -> tuple[User, uuid.UUID]:
    supa_uid = uuid.uuid4()
    return (
        User(
            id=uuid.uuid4(),
            supabase_uid=supa_uid,
            email=email,
            full_name="Test User",
            user_class="engineer",
            is_active=True,
        ),
        supa_uid,
    )


def test_cp_seed_definitions_enforce_6_roles_and_vietcombank_p0_defaults() -> None:
    role_codes = {r[0] for r in SYSTEM_ROLES}
    assert role_codes == {
        "super_admin",
        "platform_operator",
        "finance_admin",
        "product_admin",
        "ai_admin",
        "security_auditor",
    }
    assert len(SYSTEM_PERMISSIONS) >= 21

    # CR-CP-002: Vietcombank P0 enabled by default; all other gateways OFF by default
    flags_by_key = {f[0]: f[4] for f in DEFAULT_FEATURE_FLAGS}
    assert flags_by_key["payment.gateway.vietcombank"] is True
    assert flags_by_key["payment.gateway.vnpay"] is False
    assert flags_by_key["payment.gateway.momo"] is False
    assert flags_by_key["payment.gateway.zalopay"] is False
    assert flags_by_key["payment.gateway.viettel_money"] is False

    # Security Auditor is strictly read-only
    auditor_perms = next(r[4] for r in SYSTEM_ROLES if r[0] == "security_auditor")
    assert all(p.endswith(":read") for p in auditor_perms)


def test_cp_audit_redaction_masks_secrets_recursively() -> None:
    raw = {
        "bank": "VCB",
        "account_number": "0011001234567",
        "nested": {"api_key": "sk-secret", "safe": "ok"},
        "items": [{"password": "123", "name": "test"}],
    }
    redacted = redact_sensitive_fields(raw)
    assert redacted is not None
    assert redacted["bank"] == "VCB"
    assert redacted["account_number"] == "***REDACTED***"
    assert redacted["nested"]["api_key"] == "***REDACTED***"
    assert redacted["nested"]["safe"] == "ok"
    assert redacted["items"][0]["password"] == "***REDACTED***"


@pytest.mark.asyncio
async def test_cp_t01_candidate_denied_admin_endpoints_with_403(client: AsyncClient) -> None:
    user, supa_uid = _make_user("candidate@careeros.ai")
    mock_db = MagicMock()
    mock_db.add = MagicMock()
    mock_db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    empty_ctx = AdminContext(user=user, roles=frozenset(), permissions=frozenset())
    with (
        patch(
            "app.modules.admin.router.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=user),
        ),
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=user),
        ),
        patch("app.modules.admin.router.resolve_admin_context", AsyncMock(return_value=empty_ctx)),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=empty_ctx)),
    ):
        r1 = await client.get(
            "/api/v1/admin/me/permissions",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
        )
        assert r1.status_code == 403
        assert r1.json()["error"]["code"] == "ADMIN_FORBIDDEN"

        r2 = await client.get(
            "/api/v1/admin/dashboard/summary",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
        )
        assert r2.status_code == 403
        assert r2.json()["error"]["code"] == "ADMIN_FORBIDDEN"
        # Audit denial was recorded
        assert mock_db.add.called


@pytest.mark.asyncio
async def test_cp_t02_self_escalation_and_non_super_admin_grant_blocked(
    client: AsyncClient,
) -> None:
    operator, supa_uid = _make_user("operator@careeros.ai")
    other_user, _ = _make_user("target@careeros.ai")

    mock_db = MagicMock()
    mock_db.add = MagicMock()
    mock_db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    # Even with rbac.roles:assign, self-assign and super_admin grant are blocked
    op_ctx = AdminContext(
        user=operator,
        roles=frozenset({"platform_operator"}),
        permissions=frozenset({"rbac.roles:assign"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=operator),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=op_ctx)),
    ):
        # 1. Self-escalation blocked
        r_self = await client.post(
            "/api/v1/admin/role-assignments",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={
                "subject_id": str(operator.id),
                "role_code": "super_admin",
                "reason": "Attempting self escalation",
            },
        )
        assert r_self.status_code == 403
        assert r_self.json()["error"]["code"] == "SELF_ROLE_ASSIGNMENT_FORBIDDEN"

        # 2. Non-super_admin granting super_admin to another user blocked
        r_super = await client.post(
            "/api/v1/admin/role-assignments",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={
                "subject_id": str(other_user.id),
                "role_code": "super_admin",
                "reason": "Attempting super admin grant",
            },
        )
        assert r_super.status_code == 403
        assert r_super.json()["error"]["code"] == "SUPER_ADMIN_ONLY"


@pytest.mark.asyncio
async def test_cp_t14_feature_flag_toggle_and_rollback_with_audit(client: AsyncClient) -> None:
    admin, supa_uid = _make_user("admin@careeros.ai")
    flag = FeatureFlag(
        id=uuid.uuid4(),
        key="payment.gateway.vnpay",
        name_vi="VNPay",
        name_en="VNPay",
        is_enabled=False,
        scope_type="platform",
        version=1,
        previous_state=None,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=flag)
    mock_db.add = MagicMock()
    mock_db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    admin_ctx = AdminContext(
        user=admin,
        roles=frozenset({"super_admin"}),
        permissions=frozenset({"feature_flags:write", "feature_flags:read"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=admin),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=admin_ctx)),
    ):
        r_toggle = await client.patch(
            "/api/v1/admin/feature-flags/payment.gateway.vnpay",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={"is_enabled": True, "reason": "Enable for sandbox QA test"},
        )
        assert r_toggle.status_code == 200
        assert r_toggle.json()["data"]["is_enabled"] is True
        assert r_toggle.json()["data"]["version"] == 2

        r_rb = await client.post(
            "/api/v1/admin/feature-flags/payment.gateway.vnpay/rollback",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={"reason": "Emergency kill switch rollback"},
        )
        assert r_rb.status_code == 200
        assert r_rb.json()["data"]["is_enabled"] is False
        assert r_rb.json()["data"]["version"] == 3


@pytest.mark.asyncio
async def test_cp_config_versioning_and_rollback(client: AsyncClient) -> None:
    admin, supa_uid = _make_user("ai-admin@careeros.ai")
    v1 = ConfigVersion(
        id=uuid.uuid4(),
        config_key="ai.free_quota",
        category="ai_quotas",
        version=1,
        value_json={"monthly_limit": 5},
        is_active=True,
        change_reason="Initial baseline",
        created_at=datetime.now(UTC),
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[v1, v1, v1])
    mock_db.execute = AsyncMock()
    mock_db.add = MagicMock()
    mock_db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    ctx = AdminContext(
        user=admin,
        roles=frozenset({"ai_admin"}),
        permissions=frozenset({"configs:write", "configs:read"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=admin),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=ctx)),
    ):
        r_create = await client.post(
            "/api/v1/admin/configs",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={
                "config_key": "ai.free_quota",
                "category": "ai_quotas",
                "value_json": {"monthly_limit": 8},
                "change_reason": "Campaign test quota bump",
            },
        )
        assert r_create.status_code == 201
        assert r_create.json()["data"]["version"] == 2
        assert r_create.json()["data"]["value_json"] == {"monthly_limit": 8}

        r_rb = await client.post(
            "/api/v1/admin/configs/ai.free_quota/rollback/1",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={"reason": "Restore baseline limit"},
        )
        assert r_rb.status_code == 200
        assert r_rb.json()["data"]["value_json"] == {"monthly_limit": 5}


@pytest.mark.asyncio
async def test_cp_super_admin_assigns_role_successfully(client: AsyncClient) -> None:
    super_admin, supa_uid = _make_user("super@careeros.ai")
    target, _ = _make_user("finance@careeros.ai")
    finance_role = Role(
        id=uuid.uuid4(),
        code="finance_admin",
        name_vi="Quản trị tài chính",
        name_en="Finance Admin",
        is_system=True,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[target, finance_role, None])
    mock_db.add = MagicMock()
    mock_db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    ctx = AdminContext(
        user=super_admin,
        roles=frozenset({"super_admin"}),
        permissions=frozenset({"rbac.roles:assign"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=super_admin),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=ctx)),
    ):
        resp = await client.post(
            "/api/v1/admin/role-assignments",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={
                "subject_id": str(target.id),
                "role_code": "finance_admin",
                "reason": "Grant Finance Admin for Vietcombank reconciliation",
            },
        )
        assert resp.status_code == 201
        assert resp.json()["data"]["role_code"] == "finance_admin"
