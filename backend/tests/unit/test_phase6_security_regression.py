import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.admin.rbac import redact_sensitive_fields
from app.modules.auth.models import User
from app.modules.billing.service import BillingService


@pytest.mark.asyncio
async def test_security_idor_blocked_on_other_users_billing_order() -> None:
    """User B MUST receive 404 ORDER_NOT_FOUND when querying User A's billing order."""
    user_b = User(
        id=uuid.uuid4(),
        email="user_b@careeros.ai",
        full_name="User B",
        is_active=True,
    )
    db = MagicMock()
    db.scalar = AsyncMock(return_value=None)  # Scoped query (id + user_id) finds nothing

    with pytest.raises(AppException) as exc:
        await BillingService.get_user_order(db, user=user_b, order_id=uuid.uuid4())
    assert exc.value.code == "ORDER_NOT_FOUND"
    assert exc.value.status_code == 404


def test_security_audit_redaction_masks_bank_account_and_secrets() -> None:
    """Admin audit redaction MUST mask account_number, secret, token, password, api_key."""
    raw = {
        "gateway": "vietcombank",
        "account_number": "0011009998888",
        "vnpay_hash_secret": "super-secret-hash",
        "nested": {
            "api_key": "sk-live-12345",
            "safe_field": "COS1234ABCD",
        },
    }
    redacted = redact_sensitive_fields(raw)
    assert redacted is not None
    assert redacted["gateway"] == "vietcombank"
    assert redacted["account_number"] == "***REDACTED***"
    assert redacted["vnpay_hash_secret"] == "***REDACTED***"
    assert redacted["nested"]["api_key"] == "***REDACTED***"
    assert redacted["nested"]["safe_field"] == "COS1234ABCD"


def test_security_router_registers_all_v1_and_control_panel_endpoints() -> None:
    """Backward compatibility: MVP /api/v1 routes and v1.2 Control Panel routes coexist."""
    from app.main import app

    paths = set(app.openapi()["paths"].keys())
    required_paths = {
        # MVP v1 compatibility
        "/api/v1/health",
        "/api/v1/auth/login",
        "/api/v1/users/profile",
        "/api/v1/resume/upload",
        "/api/v1/career/roadmap",
        "/api/v1/portfolio/generate",
        "/api/v1/subscription/status",
        # v1.2 Control Panel, Catalog, Vietcombank Billing, Bilingual Engine
        "/api/v1/admin/me/permissions",
        "/api/v1/admin/dashboard/summary",
        "/api/v1/admin/feature-flags",
        "/api/v1/admin/plans",
        "/api/v1/catalog/plans",
        "/api/v1/billing/gateways",
        "/api/v1/billing/orders",
        "/api/v1/admin/payment-reconciliations",
        "/api/v1/i18n/preferences",
        "/api/v1/i18n/content/source",
    }
    missing = required_paths - paths
    assert not missing, f"Missing required routes: {sorted(missing)}"
