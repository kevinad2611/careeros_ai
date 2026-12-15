import time
import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest

from app.core.config import Settings
from app.core.exceptions import AppException
from app.core.rate_limit import RateLimiter
from app.core.security import AuthenticatedUser, _extract_mfa_claims, decode_access_token
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.auth.models import User
from app.modules.billing.models import Order, PaymentAttempt, ReconciliationItem
from app.modules.billing.service import BillingService
from app.modules.catalog.models import PlanVersion
from app.modules.subscription.models import Subscription


def _make_user(email: str) -> User:
    return User(id=uuid.uuid4(), email=email, full_name=email, is_active=True)


def _make_finance_ctx(user: User, perms: set[str] | None = None) -> AdminContext:
    return AdminContext(
        user=user,
        roles=frozenset({"finance_admin"}),
        permissions=frozenset(
            perms if perms is not None else {"payments:read", "payments:reconcile"}
        ),
    )


# ---------------------------------------------------------------------------
# A1 — Maker-Checker (SEC-02 / P10-GAP-06)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_a1_maker_checker_blocks_same_finance_user_self_approval() -> None:
    now = datetime.now(UTC)
    maker_user = _make_user("maker@careeros.ai")
    maker_ctx = _make_finance_ctx(maker_user)

    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261215-MC01",
        user_id=uuid.uuid4(),
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference="COSMC000001",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    item = ReconciliationItem(
        id=uuid.uuid4(),
        order_id=order.id,
        gateway_code="vietcombank",
        bank_txn_id="VCB-MC-1",
        expected_amount_vnd=99000,
        received_amount_vnd=99000,
        expected_reference="COSMC000001",
        received_reference="COSMC000001",
        beneficiary_matched=True,
        status="matched",
        submitted_by=maker_user.id,  # Same actor verified Step 1!
        created_at=now,
        updated_at=now,
    )

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[item, order])

    with pytest.raises(AppException) as exc:
        await BillingService.approve_reconciliation(db, actor=maker_ctx, item_id=item.id)
    assert exc.value.code == "SELF_APPROVAL_FORBIDDEN"
    assert exc.value.status_code == 403
    assert order.status == "pending"  # Entitlement NOT activated
    assert item.status == "matched"
    db.add.assert_called()  # Audit event recorded


@pytest.mark.asyncio
async def test_a1_maker_checker_allows_second_distinct_finance_approver() -> None:
    now = datetime.now(UTC)
    maker_user = _make_user("maker@careeros.ai")
    checker_user = _make_user("checker@careeros.ai")
    checker_ctx = _make_finance_ctx(checker_user)

    plan = PlanVersion(
        id=uuid.uuid4(),
        plan_code="monthly_premium",
        version_number=1,
        status="published",
        name_vi="Premium",
        name_en="Premium",
        billing_type="recurring",
        price_vnd=99000,
        currency="VND",
        duration_days=30,
        ai_quota_limit=None,
        is_featured=True,
        created_at=now,
        updated_at=now,
    )
    buyer_id = uuid.uuid4()
    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261215-MC02",
        user_id=buyer_id,
        plan_version_id=plan.id,
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference="COSMC000002",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    attempt = PaymentAttempt(
        id=uuid.uuid4(),
        order_id=order.id,
        gateway_code="vietcombank",
        idempotency_key="idem-mc-2",
        amount_vnd=99000,
        status="pending",
        bank_snapshot={},
        created_at=now,
        updated_at=now,
    )
    item = ReconciliationItem(
        id=uuid.uuid4(),
        order_id=order.id,
        payment_attempt_id=attempt.id,
        gateway_code="vietcombank",
        bank_txn_id="VCB-MC-2",
        expected_amount_vnd=99000,
        received_amount_vnd=99000,
        expected_reference="COSMC000002",
        received_reference="COSMC000002",
        beneficiary_matched=True,
        status="matched",
        submitted_by=maker_user.id,  # Verified by Maker
        created_at=now,
        updated_at=now,
    )
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=buyer_id,
        plan="free",
        billing_tier="free",
        status="active",
        ai_quota_limit=5,
        started_at=now,
        created_at=now,
        updated_at=now,
    )

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(
        side_effect=[item, order, plan, attempt, sub, None, order, "buyer@careeros.ai"]
    )

    res = await BillingService.approve_reconciliation(db, actor=checker_ctx, item_id=item.id)
    assert res.status == "approved"
    assert order.status == "paid"
    assert sub.billing_tier == "monthly_premium"


@pytest.mark.asyncio
async def test_a1_non_finance_actor_blocked_from_approve_reconciliation() -> None:
    non_finance = _make_finance_ctx(_make_user("op@careeros.ai"), perms={"payments:read"})
    db = MagicMock()
    with pytest.raises(AppException) as exc:
        await BillingService.approve_reconciliation(db, actor=non_finance, item_id=uuid.uuid4())
    assert exc.value.code == "ADMIN_FORBIDDEN"
    assert exc.value.status_code == 403


# ---------------------------------------------------------------------------
# A2 — Step-Up MFA (SEC-01 / P10-GAP-08)
# ---------------------------------------------------------------------------


def _make_fake_request(path: str = "/api/v1/admin/plans/1/publish") -> MagicMock:
    req = MagicMock()
    req.method = "POST"
    req.url.path = path
    req.client.host = "127.0.0.1"
    req.headers = {"user-agent": "pytest"}
    return req


@pytest.mark.asyncio
@pytest.mark.parametrize("perm", ["plans:publish", "payments:refund", "rbac.roles:assign"])
async def test_a2_step_up_mfa_blocks_aal1_token_on_high_privilege_permissions(perm: str) -> None:
    admin_user = _make_user("super@careeros.ai")
    dep = require_permission(perm)
    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()

    aal1_user = AuthenticatedUser(user_id=str(admin_user.id), email=admin_user.email, aal="aal1")
    ctx = AdminContext(
        user=admin_user,
        roles=frozenset({"super_admin"}),
        permissions=frozenset({perm}),
    )

    with (
        patch("app.modules.admin.rbac.RateLimiter.check_limit", new_callable=AsyncMock),
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            new_callable=AsyncMock,
            return_value=admin_user,
        ),
        patch(
            "app.modules.admin.rbac.resolve_admin_context",
            new_callable=AsyncMock,
            return_value=ctx,
        ),
    ):
        with pytest.raises(AppException) as exc:
            await dep(_make_fake_request(), aal1_user, db)
        assert exc.value.code == "MFA_STEP_UP_REQUIRED"
        assert exc.value.status_code == 403
        db.add.assert_called()  # Audit event recorded


@pytest.mark.asyncio
async def test_a2_step_up_mfa_allows_fresh_aal2_and_blocks_expired_mfa_or_missing_perm() -> None:
    admin_user = _make_user("super@careeros.ai")
    dep = require_permission("payments:refund")
    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    now_ts = int(time.time())

    # 1) Fresh AAL2 + permission -> ALLOWED
    fresh_aal2 = AuthenticatedUser(
        user_id=str(admin_user.id),
        email=admin_user.email,
        aal="aal2",
        amr=("password", "totp"),
        mfa_verified_at=now_ts - 60,
    )
    ctx_ok = AdminContext(
        user=admin_user,
        roles=frozenset({"super_admin"}),
        permissions=frozenset({"payments:refund"}),
    )
    with (
        patch("app.modules.admin.rbac.RateLimiter.check_limit", new_callable=AsyncMock),
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            new_callable=AsyncMock,
            return_value=admin_user,
        ),
        patch(
            "app.modules.admin.rbac.resolve_admin_context",
            new_callable=AsyncMock,
            return_value=ctx_ok,
        ),
    ):
        result = await dep(_make_fake_request(), fresh_aal2, db)
        assert result.user.id == admin_user.id

    # 2) Expired MFA timestamp -> DENIED (403 MFA_STEP_UP_REQUIRED)
    stale_aal2 = AuthenticatedUser(
        user_id=str(admin_user.id),
        email=admin_user.email,
        aal="aal2",
        mfa_verified_at=now_ts - 7200,  # > 3600s max age
    )
    with (
        patch("app.modules.admin.rbac.RateLimiter.check_limit", new_callable=AsyncMock),
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            new_callable=AsyncMock,
            return_value=admin_user,
        ),
        patch(
            "app.modules.admin.rbac.resolve_admin_context",
            new_callable=AsyncMock,
            return_value=ctx_ok,
        ),
    ):
        with pytest.raises(AppException) as exc:
            await dep(_make_fake_request(), stale_aal2, db)
        assert exc.value.code == "MFA_STEP_UP_REQUIRED"
        assert exc.value.status_code == 403

    # 3) Fresh AAL2 but missing permission -> DENIED (403 ADMIN_FORBIDDEN)
    ctx_no_perm = AdminContext(
        user=admin_user,
        roles=frozenset({"platform_operator"}),
        permissions=frozenset({"users:read"}),
    )
    with (
        patch("app.modules.admin.rbac.RateLimiter.check_limit", new_callable=AsyncMock),
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            new_callable=AsyncMock,
            return_value=admin_user,
        ),
        patch(
            "app.modules.admin.rbac.resolve_admin_context",
            new_callable=AsyncMock,
            return_value=ctx_no_perm,
        ),
    ):
        with pytest.raises(AppException) as exc:
            await dep(_make_fake_request(), fresh_aal2, db)
        assert exc.value.code == "ADMIN_FORBIDDEN"
        assert exc.value.status_code == 403


def test_a2_extract_mfa_claims_and_tampered_token_rejected() -> None:
    now_ts = int(time.time())
    aal, amr, ts = _extract_mfa_claims(
        {
            "aal": "aal2",
            "amr": [
                {"method": "password", "timestamp": now_ts - 300},
                {"method": "totp", "timestamp": now_ts - 30},
            ],
        }
    )
    assert aal == "aal2"
    assert "totp" in amr
    assert ts == now_ts - 30

    with pytest.raises(AppException) as exc:
        decode_access_token("tampered.jwt.signature")
    assert exc.value.code == "INVALID_TOKEN"
    assert exc.value.status_code == 401


# ---------------------------------------------------------------------------
# A3 — Production JWT iss/aud validation
# ---------------------------------------------------------------------------


def test_a3_production_jwt_enforces_issuer_and_audience() -> None:
    prod_settings = Settings(
        app_env="production",
        supabase_url="https://example.supabase.co",
        supabase_jwt_secret="prod-secret-key-32-chars-minimum-1234",
        jwt_algorithm="HS256",
        jwt_expected_audience="authenticated",
    )
    bad_token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "iss": "https://attacker.example/auth/v1",
            "aud": "authenticated",
            "exp": int(time.time()) + 300,
        },
        prod_settings.supabase_jwt_secret,
        algorithm="HS256",
    )
    with patch("app.core.security.get_settings", return_value=prod_settings):
        with pytest.raises(AppException) as exc:
            decode_access_token(bad_token)
        assert exc.value.code == "INVALID_TOKEN"
        assert exc.value.status_code == 401


# ---------------------------------------------------------------------------
# A4 — Rate Limiting (429 RATE_LIMIT_EXCEEDED)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_a4_rate_limiter_blocks_when_threshold_exceeded() -> None:
    fake_pipe = MagicMock()
    fake_pipe.__aenter__ = AsyncMock(return_value=fake_pipe)
    fake_pipe.__aexit__ = AsyncMock(return_value=False)
    fake_pipe.execute = AsyncMock(return_value=[0, 1, 11, True])  # 11 > 10/hour

    fake_redis = MagicMock()
    fake_redis.pipeline.return_value = fake_pipe

    limiter = RateLimiter(redis_client=fake_redis)
    with pytest.raises(AppException) as exc:
        await limiter.check_limit("billing_orders:u1", max_requests=10, window_seconds=3600)
    assert exc.value.code == "RATE_LIMIT_EXCEEDED"
    assert exc.value.status_code == 429


# ---------------------------------------------------------------------------
# A5 — Dev Payment Endpoint Blocked in Production
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_a5_dev_complete_payment_rejected_in_production() -> None:
    from app.modules.subscription.router import dev_complete_payment
    from app.modules.subscription.schemas import DevCompletePaymentRequest

    prod_settings = Settings(app_env="production")
    with patch("app.modules.subscription.router.get_settings", return_value=prod_settings):
        with pytest.raises(AppException) as exc:
            await dev_complete_payment(
                payload=DevCompletePaymentRequest(payment_id=uuid.uuid4()),
                request=_make_fake_request("/api/v1/subscription/dev/complete-payment"),
                current_user=AuthenticatedUser(user_id=str(uuid.uuid4())),
                db=MagicMock(),
            )
        assert exc.value.code == "DEV_ENDPOINT_DISABLED"
        assert exc.value.status_code == 403
