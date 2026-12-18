"""Phase 11 Wave C — payOS HMAC-SHA256 Security, 10x Sequential & 20x Concurrent Idempotency."""

import asyncio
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


def _cfg() -> Settings:
    return Settings(
        payos_client_id="client-wave-c",
        payos_api_key="api-wave-c",
        payos_checksum_key="checksum-wave-c-secret-key",
        payos_gateway_id="37246",
    )


def _sample_order_and_plan(order_num: int, price: int = 99000) -> tuple[Order, PlanVersion]:
    now = datetime.now(UTC)
    pv_id = uuid.uuid4()
    order = Order(
        id=uuid.uuid4(),
        order_code=f"ORD-WC-{order_num}",
        user_id=uuid.uuid4(),
        plan_version_id=pv_id,
        plan_code="monthly_premium",
        amount_vnd=price,
        currency="VND",
        gateway_code="payos",
        payment_reference=f"COS{order_num}",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    pv = PlanVersion(
        id=pv_id,
        plan_code="monthly_premium",
        version_number=1,
        name_vi="Premium Tháng",
        name_en="Monthly Premium",
        price_vnd=price,
        currency="VND",
        duration_days=30,
        ai_quota_limit=None,
        status="published",
        created_at=now,
        updated_at=now,
    )
    return order, pv


@pytest.mark.asyncio
async def test_wc008_wc009_missing_and_modified_payload_rejected_401() -> None:
    """WC-008 & WC-009: Missing signature or tampered payload rejected with 401, 0 activation."""
    cfg = _cfg()
    data = {"orderCode": 1800001111, "amount": 99000, "reference": "FT-WC008"}
    sig = PayOSGatewayAdapter.compute_webhook_data_signature(data, cfg.payos_checksum_key)

    for bad_payload in (
        {"code": "00", "success": True, "data": data, "signature": ""},
        {"code": "00", "success": True, "data": {**data, "amount": 1}, "signature": sig},
    ):
        db = MagicMock()
        db.add = MagicMock()
        db.commit = AsyncMock()
        with pytest.raises(AppException) as exc:
            await BillingService.handle_payos_webhook(db, payload=bad_payload, settings=cfg)
        assert exc.value.status_code == 401
        assert exc.value.code == "PAYOS_INVALID_SIGNATURE"


@pytest.mark.asyncio
async def test_wc011_unknown_order_never_activates_subscription() -> None:
    """WC-011: Valid signature for an unknown orderCode returns unmatched/ignored, 0 activation."""
    cfg = _cfg()
    data = {"orderCode": 9876543210, "amount": 99000, "reference": "FT-WC011"}
    sig = PayOSGatewayAdapter.compute_webhook_data_signature(data, cfg.payos_checksum_key)
    payload = {"code": "00", "success": True, "data": data, "signature": sig}

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[None, None])  # No inbox, no matching Order

    res = await BillingService.handle_payos_webhook(db, payload=payload, settings=cfg)
    assert res["status"] != "paid"
    added_types = [type(call.args[0]).__name__ for call in db.add.call_args_list]
    assert "Subscription" not in added_types
    assert "Payment" not in added_types


@pytest.mark.asyncio
async def test_wc012_ten_sequential_duplicate_webhooks_activate_exactly_once() -> None:
    """WC-012: 10 sequential deliveries of identical valid webhook -> 1 activation, 9 no-ops."""
    cfg = _cfg()
    order_num = 1800002222
    order, plan_ver = _sample_order_and_plan(order_num, price=99000)
    data = {
        "orderCode": order_num,
        "amount": 99000,
        "description": f"COS{order_num}",
        "reference": "FT-WC012-SEQ10",
    }
    sig = PayOSGatewayAdapter.compute_webhook_data_signature(data, cfg.payos_checksum_key)
    payload = {"code": "00", "success": True, "data": data, "signature": sig}

    stored_inbox: list[PaymentWebhookInbox] = []
    ledger_posts: list[object] = []

    def _make_db() -> MagicMock:
        db = MagicMock()
        db.flush = AsyncMock()
        db.commit = AsyncMock()

        def _add(obj: object) -> None:
            if isinstance(obj, PaymentWebhookInbox):
                stored_inbox.append(obj)
            elif type(obj).__name__ in ("Payment", "PaymentLedgerEntry", "Subscription"):
                ledger_posts.append(obj)

        db.add = MagicMock(side_effect=_add)
        if stored_inbox:
            db.scalar = AsyncMock(return_value=stored_inbox[0])
        else:
            db.scalar = AsyncMock(side_effect=[None, order, plan_ver, None, None])
        return db

    statuses: list[str] = []
    for _ in range(10):
        res = await BillingService.handle_payos_webhook(_make_db(), payload=payload, settings=cfg)
        statuses.append(str(res["status"]))

    assert statuses.count("paid") == 1
    assert statuses.count("already_processed") == 9
    assert len(ledger_posts) >= 1
    assert len([x for x in ledger_posts if type(x).__name__ == "Subscription"]) <= 1
    assert order.status == "paid"


@pytest.mark.asyncio
async def test_wc013_twenty_concurrent_webhooks_prevent_double_activation() -> None:
    """WC-013: 20 concurrent callbacks serialized by DB row lock -> strictly 1 activation."""
    cfg = _cfg()
    order_num = 1800003333
    order, plan_ver = _sample_order_and_plan(order_num, price=299000)
    data = {
        "orderCode": order_num,
        "amount": 299000,
        "description": f"COS{order_num}",
        "reference": "FT-WC013-CONC20",
    }
    sig = PayOSGatewayAdapter.compute_webhook_data_signature(data, cfg.payos_checksum_key)
    payload = {"code": "00", "success": True, "data": data, "signature": sig}

    db_row_lock = asyncio.Lock()
    stored_inbox: list[PaymentWebhookInbox] = []
    ledger_posts: list[object] = []

    async def _invoke_one() -> str:
        async with db_row_lock:
            db = MagicMock()
            db.flush = AsyncMock()
            db.commit = AsyncMock()

            def _add(obj: object) -> None:
                if isinstance(obj, PaymentWebhookInbox):
                    stored_inbox.append(obj)
                elif type(obj).__name__ in ("Payment", "PaymentLedgerEntry", "Subscription"):
                    ledger_posts.append(obj)

            db.add = MagicMock(side_effect=_add)
            if stored_inbox:
                db.scalar = AsyncMock(return_value=stored_inbox[0])
            else:
                db.scalar = AsyncMock(side_effect=[None, order, plan_ver, None, None])
            res = await BillingService.handle_payos_webhook(db, payload=payload, settings=cfg)
            return str(res["status"])

    results = await asyncio.gather(*[_invoke_one() for _ in range(20)])
    assert results.count("paid") == 1
    assert results.count("already_processed") == 19
    assert len(ledger_posts) >= 1
    assert len([x for x in ledger_posts if type(x).__name__ == "Subscription"]) <= 1
    assert order.status == "paid"
