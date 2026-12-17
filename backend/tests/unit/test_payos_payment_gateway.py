"""payOS Automated VietQR Payment Gateway security, webhook & idempotency tests."""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.config import Settings
from app.core.exceptions import AppException
from app.modules.billing.adapters import PayOSGatewayAdapter
from app.modules.billing.models import Order, PaymentWebhookInbox
from app.modules.billing.service import BillingService
from app.modules.catalog.models import PlanVersion


def _payos_settings() -> Settings:
    return Settings(
        payos_client_id="client-test-123",
        payos_api_key="api-key-test-456",
        payos_checksum_key="super-secret-checksum-key-789",
        payos_gateway_id="37246",
    )


def test_payos_request_and_webhook_hmac_sha256_verification() -> None:
    """payOS HMAC-SHA256 signatures validate cleanly and reject tampered payloads."""
    cfg = _payos_settings()
    adapter = PayOSGatewayAdapter()

    req_sig = adapter.compute_request_signature(
        amount=99000,
        cancel_url="https://careeros.ai/billing?cancelled=1",
        description="COS1234567890",
        order_code=1234567890,
        return_url="https://careeros.ai/billing/result?provider=payos",
        checksum_key=cfg.payos_checksum_key,
    )
    assert len(req_sig) == 64

    data = {
        "orderCode": 1234567890,
        "amount": 99000,
        "description": "COS1234567890",
        "reference": "FT263510001",
    }
    valid_sig = adapter.compute_webhook_data_signature(data, cfg.payos_checksum_key)
    assert adapter.verify_webhook(payload={"data": data}, signature=valid_sig, settings=cfg) is True
    assert (
        adapter.verify_webhook(payload={"data": data}, signature="bad-sig", settings=cfg) is False
    )
    tampered = {**data, "amount": 1000}
    assert (
        adapter.verify_webhook(payload={"data": tampered}, signature=valid_sig, settings=cfg)
        is False
    )


@pytest.mark.asyncio
async def test_payos_webhook_rejects_invalid_signature_with_401() -> None:
    """Invalid payOS webhook signature is rejected with 401 and logged to inbox."""
    cfg = _payos_settings()
    db = MagicMock()
    db.add = MagicMock()
    db.commit = AsyncMock()

    with pytest.raises(AppException) as exc_info:
        await BillingService.handle_payos_webhook(
            db,
            payload={
                "code": "00",
                "success": True,
                "data": {"orderCode": 9999999999, "amount": 99000, "reference": "FT-BAD"},
                "signature": "forged-signature",
            },
            settings=cfg,
        )
    assert exc_info.value.code == "PAYOS_INVALID_SIGNATURE"
    assert exc_info.value.status_code == 401
    assert db.add.call_count == 1


@pytest.mark.asyncio
async def test_payos_webhook_activates_subscription_and_is_idempotent() -> None:
    """Valid signed payOS webhook activates plan once; duplicate delivery is idempotent."""
    cfg = _payos_settings()
    now = datetime.now(UTC)
    order_num = 1700001234
    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261217-PAYOS1",
        user_id=uuid.uuid4(),
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="payos",
        payment_reference=f"COS{order_num}",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    plan_ver = PlanVersion(
        id=order.plan_version_id,
        plan_code="monthly_premium",
        version_number=1,
        name_vi="Premium Tháng",
        name_en="Monthly Premium",
        price_vnd=99000,
        currency="VND",
        duration_days=30,
        ai_quota_limit=None,
        status="published",
        created_at=now,
        updated_at=now,
    )
    data = {
        "orderCode": order_num,
        "amount": 99000,
        "description": f"COS{order_num}",
        "reference": "FT263510099",
    }
    sig = PayOSGatewayAdapter.compute_webhook_data_signature(data, cfg.payos_checksum_key)
    webhook_payload = {"code": "00", "success": True, "data": data, "signature": sig}

    # 1. First delivery -> activates subscription & marks order paid
    db1 = MagicMock()
    db1.add = MagicMock()
    db1.flush = AsyncMock()
    db1.commit = AsyncMock()
    db1.scalar = AsyncMock(side_effect=[None, order, plan_ver, None, None])

    res1 = await BillingService.handle_payos_webhook(db1, payload=webhook_payload, settings=cfg)
    assert res1["status"] == "paid"
    assert order.status == "paid"

    # 2. Duplicate delivery -> already_processed, zero second activation
    processed_inbox = PaymentWebhookInbox(
        id=uuid.uuid4(),
        gateway_code="payos",
        event_id="payos:FT263510099",
        signature_valid=True,
        payload_json=webhook_payload,
        processing_status="processed",
        received_at=now,
        created_at=now,
    )
    db2 = MagicMock()
    db2.scalar = AsyncMock(return_value=processed_inbox)
    res2 = await BillingService.handle_payos_webhook(db2, payload=webhook_payload, settings=cfg)
    assert res2["status"] == "already_processed"


@pytest.mark.asyncio
async def test_payos_webhook_blocks_amount_mismatch_without_activating() -> None:
    """Underpaid payOS webhook is routed to mismatch and NEVER activates subscription."""
    cfg = _payos_settings()
    now = datetime.now(UTC)
    order_num = 1700005678
    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261217-UNDER",
        user_id=uuid.uuid4(),
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="payos",
        payment_reference=f"COS{order_num}",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    data = {
        "orderCode": order_num,
        "amount": 50000,  # Wrong amount!
        "description": f"COS{order_num}",
        "reference": "FT263510088",
    }
    sig = PayOSGatewayAdapter.compute_webhook_data_signature(data, cfg.payos_checksum_key)
    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[None, order])

    res = await BillingService.handle_payos_webhook(
        db,
        payload={"code": "00", "success": True, "data": data, "signature": sig},
        settings=cfg,
    )
    assert res["status"] == "amount_mismatch"
    assert order.status == "pending"


@pytest.mark.asyncio
async def test_sepay_webhook_rejects_bad_apikey_and_activates_valid_payment() -> None:
    """SePay webhook enforces constant-time Apikey auth and activates exact-amount payment."""
    cfg = Settings(
        sepay_api_key="sepay-secret-key-999",
        sepay_account_number="0123456789",
        sepay_bank_code="VCB",
    )
    now = datetime.now(UTC)
    db_bad = MagicMock()
    db_bad.add = MagicMock()
    db_bad.commit = AsyncMock()
    with pytest.raises(AppException) as exc_bad:
        await BillingService.handle_sepay_webhook(
            db_bad,
            payload={
                "id": 101,
                "transferType": "in",
                "transferAmount": 99000,
                "content": "COSABCDEF12",
            },
            auth_header="Apikey wrong-key",
            settings=cfg,
        )
    assert exc_bad.value.code == "SEPAY_INVALID_API_KEY"
    assert exc_bad.value.status_code == 401

    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261217-SEPAY1",
        user_id=uuid.uuid4(),
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="sepay",
        payment_reference="COSABCDEF12",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    plan_ver = PlanVersion(
        id=order.plan_version_id,
        plan_code="monthly_premium",
        version_number=1,
        name_vi="Premium Tháng",
        name_en="Monthly Premium",
        price_vnd=99000,
        currency="VND",
        duration_days=30,
        ai_quota_limit=None,
        status="published",
        created_at=now,
        updated_at=now,
    )
    db_ok = MagicMock()
    db_ok.add = MagicMock()
    db_ok.flush = AsyncMock()
    db_ok.commit = AsyncMock()
    db_ok.scalar = AsyncMock(side_effect=[None, order, plan_ver, None])

    res = await BillingService.handle_sepay_webhook(
        db_ok,
        payload={
            "id": 9001,
            "transferType": "in",
            "transferAmount": 99000,
            "content": "Thanh toan goi COSABCDEF12",
        },
        auth_header="Apikey sepay-secret-key-999",
        settings=cfg,
    )
    assert res["status"] == "paid"
    assert order.status == "paid"
