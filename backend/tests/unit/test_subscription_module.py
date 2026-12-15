import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import jwt
import pytest
from httpx import AsyncClient

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import AppException
from app.main import app
from app.modules.auth.models import User
from app.modules.subscription.gateways.momo import sign_momo_raw
from app.modules.subscription.gateways.vnpay import sign_vnpay_params
from app.modules.subscription.models import Payment, Subscription
from app.modules.subscription.quota import enforce_ai_quota_for_user


def _make_jwt(subject: str) -> str:
    settings = get_settings()
    claims: dict[str, object] = {
        "sub": subject,
        "email": "billing@careeros.ai",
        "aud": settings.jwt_expected_audience,
        "exp": datetime.now(UTC) + timedelta(hours=1),
    }
    if settings.supabase_url:
        claims["iss"] = f"{settings.supabase_url.rstrip('/')}/auth/v1"
    return jwt.encode(
        claims,
        settings.supabase_jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


@pytest.fixture(autouse=True)
def cleanup_overrides():
    yield
    app.dependency_overrides.clear()


async def test_fr025_ai_quota_guard_blocks_6th_free_request_with_402_and_allows_premium() -> None:
    user_id = uuid.uuid4()
    free_sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="free",
        status="active",
        ai_quota_limit=5,
        started_at=datetime.now(UTC),
    )

    # 4/5 used -> allowed
    db_ok = MagicMock()
    db_ok.scalar = AsyncMock(side_effect=[free_sub, 4])
    await enforce_ai_quota_for_user(db_ok, user_id)

    # 5/5 used -> 6th request blocked with HTTP 402
    db_blocked = MagicMock()
    db_blocked.scalar = AsyncMock(side_effect=[free_sub, 5])
    with pytest.raises(AppException) as exc_info:
        await enforce_ai_quota_for_user(db_blocked, user_id)
    assert exc_info.value.status_code == 402
    assert exc_info.value.code == "AI_QUOTA_EXCEEDED"

    # Active Premium -> unlimited (never queries count)
    premium_sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="premium",
        status="active",
        ai_quota_limit=None,
        started_at=datetime.now(UTC),
        expires_at=datetime.now(UTC) + timedelta(days=20),
    )
    db_premium = MagicMock()
    db_premium.scalar = AsyncMock(return_value=premium_sub)
    await enforce_ai_quota_for_user(db_premium, user_id)


async def test_fr022_get_subscription_status_returns_quota_and_history(
    client: AsyncClient,
) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="billing@careeros.ai",
        full_name="Billing User",
        user_class="engineer",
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

    payments_scalars = MagicMock()
    payments_scalars.all.return_value = []

    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, sub, 3])
    db.scalars = AsyncMock(return_value=payments_scalars)
    app.dependency_overrides[get_db] = lambda: db

    token = _make_jwt(str(supabase_uid))
    resp = await client.get(
        "/api/v1/subscription/status",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["plan"] == "free"
    assert data["ai_quota_limit"] == 5
    assert data["ai_quota_used"] == 3
    assert data["ai_quota_remaining"] == 2


@pytest.mark.parametrize("gateway", ["vnpay", "momo"])
async def test_fr023_checkout_vnpay_and_momo_creates_99k_payment(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
    gateway: str,
) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "vnpay_tmn_code", "TEST_TMN_CODE")
    monkeypatch.setattr(settings, "vnpay_hash_secret", "TEST_VNPAY_SECRET")
    monkeypatch.setattr(settings, "momo_partner_code", "TEST_MOMO_PARTNER")
    monkeypatch.setattr(settings, "momo_access_key", "TEST_MOMO_ACCESS")
    monkeypatch.setattr(settings, "momo_secret_key", "TEST_MOMO_SECRET")

    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="billing@careeros.ai",
        full_name="Billing User",
        user_class="engineer",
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
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, sub])
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db

    token = _make_jwt(str(supabase_uid))
    resp = await client.post(
        "/api/v1/subscription/checkout",
        headers={"Authorization": f"Bearer {token}"},
        json={"plan": "premium", "gateway": gateway},
    )

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["gateway"] == gateway
    assert data["amount"] == 99000
    assert data["currency"] == "VND"
    assert data["sandbox_mode"] is False
    assert data["checkout_url"].startswith("https://")


async def test_fr023_checkout_dev_sandbox_fallback_when_gateway_keys_missing(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "app_env", "development")
    monkeypatch.setattr(settings, "vnpay_tmn_code", "")
    monkeypatch.setattr(settings, "vnpay_hash_secret", "")

    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="sandbox@careeros.ai",
        full_name="Sandbox User",
        user_class="engineer",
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
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, sub])
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db

    resp = await client.post(
        "/api/v1/subscription/checkout",
        headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
        json={"gateway": "vnpay", "billing_tier": "monthly_premium"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["sandbox_mode"] is True
    assert "mode=sandbox" in data["checkout_url"]


async def test_fr024_vnpay_webhook_verifies_hmac_upgrades_premium_and_is_idempotent(
    client: AsyncClient,
) -> None:
    settings = get_settings()
    secret = settings.vnpay_hash_secret or "dev_vnpay_secret"
    user_id = uuid.uuid4()
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="free",
        status="active",
        ai_quota_limit=5,
        started_at=datetime.now(UTC),
    )
    payment = Payment(
        id=uuid.uuid4(),
        user_id=user_id,
        subscription_id=sub.id,
        gateway="vnpay",
        idempotency_key="vnpay_order_001",
        amount=99000,
        currency="VND",
        status="pending",
        retry_count=0,
        raw_payload={},
    )

    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[payment, sub, payment])
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db

    # 1. Invalid signature -> 403
    bad_resp = await client.post(
        "/api/v1/subscription/webhook/vnpay",
        json={"vnp_TxnRef": "vnpay_order_001", "vnp_SecureHash": "forged_hash"},
    )
    assert bad_resp.status_code == 403
    assert bad_resp.json()["error"]["code"] == "INVALID_PAYMENT_SIGNATURE"

    # 2. Valid HMAC-SHA512 -> upgrades to Premium
    params = {
        "vnp_TxnRef": "vnpay_order_001",
        "vnp_TransactionNo": "VNP9990001",
        "vnp_Amount": str(99000 * 100),
        "vnp_ResponseCode": "00",
    }
    params["vnp_SecureHash"] = sign_vnpay_params(params, secret)

    ok_resp = await client.post("/api/v1/subscription/webhook/vnpay", json=params)
    assert ok_resp.status_code == 200
    assert ok_resp.json()["data"]["payment_status"] == "succeeded"
    assert ok_resp.json()["data"]["idempotent"] is False
    assert sub.plan == "premium"
    assert sub.ai_quota_limit is None
    assert payment.status == "succeeded"

    # 3. Duplicate webhook call -> idempotent 200
    dup_resp = await client.post("/api/v1/subscription/webhook/vnpay", json=params)
    assert dup_resp.status_code == 200
    assert dup_resp.json()["data"]["idempotent"] is True


async def test_fr024_momo_webhook_verifies_hmac_and_upgrades_premium(
    client: AsyncClient,
) -> None:
    settings = get_settings()
    secret = settings.momo_secret_key or "dev_momo_secret"
    access_key = settings.momo_access_key
    user_id = uuid.uuid4()
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="free",
        status="active",
        ai_quota_limit=5,
        started_at=datetime.now(UTC),
    )
    payment = Payment(
        id=uuid.uuid4(),
        user_id=user_id,
        subscription_id=sub.id,
        gateway="momo",
        idempotency_key="momo_order_001",
        amount=99000,
        currency="VND",
        status="pending",
        retry_count=0,
        raw_payload={},
    )
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[payment, sub])
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db

    payload: dict[str, object] = {
        "partnerCode": "MOMO",
        "orderId": "momo_order_001",
        "requestId": "req-001",
        "amount": 99000,
        "orderInfo": "CareerOS AI Premium",
        "orderType": "momo_wallet",
        "transId": 888777666,
        "resultCode": 0,
        "message": "Successful.",
        "payType": "qr",
        "responseTime": 1733730000,
        "extraData": "",
    }
    raw_sig = (
        f"accessKey={access_key}"
        f"&amount={payload['amount']}"
        f"&extraData={payload['extraData']}"
        f"&message={payload['message']}"
        f"&orderId={payload['orderId']}"
        f"&orderInfo={payload['orderInfo']}"
        f"&orderType={payload['orderType']}"
        f"&partnerCode={payload['partnerCode']}"
        f"&payType={payload['payType']}"
        f"&requestId={payload['requestId']}"
        f"&responseTime={payload['responseTime']}"
        f"&resultCode={payload['resultCode']}"
        f"&transId={payload['transId']}"
    )
    payload["signature"] = sign_momo_raw(raw_sig, secret)

    resp = await client.post("/api/v1/subscription/webhook/momo", json=payload)
    assert resp.status_code == 200
    assert resp.json()["data"]["payment_status"] == "succeeded"
    assert sub.plan == "premium"
    assert sub.ai_quota_limit is None


async def test_dev_quota_bypass_only_applies_in_development(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings()
    user_id = uuid.uuid4()

    # In development with AI_QUOTA_ENFORCED=false -> bypasses quota check completely
    monkeypatch.setattr(settings, "app_env", "development")
    monkeypatch.setattr(settings, "ai_quota_enforced", False)
    assert settings.is_ai_quota_bypassed is True
    db_unused = MagicMock()
    db_unused.scalar = AsyncMock()
    await enforce_ai_quota_for_user(db_unused, user_id)
    db_unused.scalar.assert_not_awaited()

    # In production, quota is ALWAYS enforced even if ai_quota_enforced=False
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "ai_quota_enforced", False)
    assert settings.is_ai_quota_bypassed is False


async def test_checkout_job_hunt_pass_tier_sets_49k_and_14_days(client: AsyncClient) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="pass@careeros.ai",
        full_name="Job Hunter",
        user_class="engineer",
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
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, sub])
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db

    resp = await client.post(
        "/api/v1/subscription/checkout",
        headers={"Authorization": f"Bearer {_make_jwt(str(supabase_uid))}"},
        json={"gateway": "vnpay", "billing_tier": "job_hunt_pass"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["billing_tier"] == "job_hunt_pass"
    assert data["amount"] == 49000
    assert data["duration_days"] == 14


async def test_p716_job_hunt_pass_can_upgrade_to_monthly_premium_and_dev_sandbox_completes(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "app_env", "development")

    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="upgrade@careeros.ai",
        full_name="Upgrade Tester",
        user_class="engineer",
        is_active=True,
    )
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="premium",
        billing_tier="job_hunt_pass",
        status="active",
        ai_quota_limit=None,
        started_at=datetime.now(UTC),
        expires_at=datetime.now(UTC) + timedelta(days=10),
    )

    # 1. Re-purchasing job_hunt_pass while active -> 409 ALREADY_ON_TIER
    db1 = MagicMock()
    db1.scalar = AsyncMock(side_effect=[user, sub])
    app.dependency_overrides[get_db] = lambda: db1
    token = _make_jwt(str(supabase_uid))
    dup_resp = await client.post(
        "/api/v1/subscription/checkout",
        headers={"Authorization": f"Bearer {token}"},
        json={"gateway": "vnpay", "billing_tier": "job_hunt_pass"},
    )
    assert dup_resp.status_code == 409
    assert dup_resp.json()["error"]["code"] == "ALREADY_ON_TIER"

    # 2. Upgrading job_hunt_pass -> monthly_premium succeeds (200)
    db2 = MagicMock()
    db2.scalar = AsyncMock(side_effect=[user, sub])
    db2.add = MagicMock()
    db2.flush = AsyncMock()
    db2.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db2
    up_resp = await client.post(
        "/api/v1/subscription/checkout",
        headers={"Authorization": f"Bearer {token}"},
        json={"gateway": "momo", "billing_tier": "monthly_premium"},
    )
    assert up_resp.status_code == 200
    assert up_resp.json()["data"]["billing_tier"] == "monthly_premium"
    assert up_resp.json()["data"]["amount"] == 99000

    # 3. Dev Sandbox payment completion activates monthly_premium
    payment_id = uuid.uuid4()
    pending_payment = Payment(
        id=payment_id,
        user_id=user_id,
        subscription_id=sub.id,
        gateway="momo",
        idempotency_key=f"momo_{payment_id.hex}",
        amount=99000,
        currency="VND",
        status="pending",
        retry_count=0,
        raw_payload={"billing_tier": "monthly_premium", "duration_days": 30},
    )
    db3 = MagicMock()
    db3.scalar = AsyncMock(side_effect=[user, pending_payment, pending_payment, sub])
    db3.add = MagicMock()
    db3.flush = AsyncMock()
    db3.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db3

    done_resp = await client.post(
        "/api/v1/subscription/dev/complete-payment",
        headers={"Authorization": f"Bearer {token}"},
        json={"payment_id": str(payment_id), "outcome": "succeeded"},
    )
    assert done_resp.status_code == 200
    assert done_resp.json()["data"]["payment_status"] == "succeeded"
    assert sub.billing_tier == "monthly_premium"

    # 4. In production, dev/complete-payment is strictly forbidden (403)
    monkeypatch.setattr(settings, "app_env", "production")
    db4 = MagicMock()
    db4.scalar = AsyncMock(side_effect=[user])
    app.dependency_overrides[get_db] = lambda: db4
    prod_resp = await client.post(
        "/api/v1/subscription/dev/complete-payment",
        headers={"Authorization": f"Bearer {token}"},
        json={"payment_id": str(payment_id), "outcome": "succeeded"},
    )
    assert prod_resp.status_code == 403
