import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.config import Settings
from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext
from app.modules.auth.models import User
from app.modules.billing.adapters import VietcombankTransferAdapter
from app.modules.billing.models import Order, PaymentAttempt, ReconciliationItem
from app.modules.billing.schemas import (
    CreateOrderRequest,
    ReconciliationVerifyRequest,
    RefundOrderRequest,
)
from app.modules.billing.service import BillingService
from app.modules.catalog.models import PlanVersion
from app.modules.subscription.models import Subscription


def _make_user(email: str = "buyer@careeros.ai") -> User:
    return User(
        id=uuid.uuid4(),
        email=email,
        full_name="Test Buyer",
        is_active=True,
    )


def _make_finance_ctx() -> AdminContext:
    admin = _make_user("finance@careeros.ai")
    return AdminContext(
        user=admin,
        roles=frozenset({"finance_admin"}),
        permissions=frozenset({"payments:read", "payments:reconcile", "payments:refund"}),
    )


def _make_published_plan(plan_code: str = "monthly_premium", price_vnd: int = 99000) -> PlanVersion:
    now = datetime.now(UTC)
    return PlanVersion(
        id=uuid.uuid4(),
        plan_code=plan_code,
        version_number=1,
        status="published",
        name_vi="Gói Premium Tháng",
        name_en="Monthly Premium",
        billing_type="recurring",
        price_vnd=price_vnd,
        currency="VND",
        duration_days=30,
        ai_quota_limit=None,
        is_featured=True,
        created_at=now,
        updated_at=now,
    )


def test_vietcombank_adapter_never_hardcodes_secrets_when_unconfigured() -> None:
    adapter = VietcombankTransferAdapter()
    empty_cfg = Settings(vcb_bank_bin="", vcb_account_number="", vcb_account_name="")
    assert adapter.is_bank_config_ready(empty_cfg) is False

    res = adapter.create_payment(
        order_code="ORD-20261214-ABCD1234",
        amount_vnd=99000,
        payment_reference="COSABCD1234",
        settings=empty_cfg,
    )
    assert res.qr_payload is None
    assert res.bank_snapshot["bank_config_ready"] is False
    assert res.bank_snapshot["account_number"] == ""
    assert res.bank_snapshot["account_name"] == ""


def test_vietcombank_adapter_generates_vietqr_when_secrets_configured() -> None:
    adapter = VietcombankTransferAdapter()
    cfg = Settings(
        vcb_bank_bin="970436",
        vcb_account_number="0011009998888",
        vcb_account_name="CONG TY CAREEROS",
        vcb_branch="Ho Chi Minh",
    )
    assert adapter.is_bank_config_ready(cfg) is True
    res = adapter.create_payment(
        order_code="ORD-20261214-ABCD1234",
        amount_vnd=99000,
        payment_reference="COSABCD1234",
        settings=cfg,
    )
    assert res.qr_payload is not None
    assert "970436-0011009998888" in res.qr_payload
    assert "amount=99000" in res.qr_payload
    assert "addInfo=COSABCD1234" in res.qr_payload


@pytest.mark.asyncio
async def test_cr_cp_002_c_disabled_gateways_hidden_and_rejected() -> None:
    db = MagicMock()

    async def _scalar_side_effect(stmt):  # type: ignore[no-untyped-def]
        sql = str(stmt)
        if "feature_flags" in sql:
            return None  # Default policy: only vietcombank enabled
        return None

    db.scalar = AsyncMock(side_effect=_scalar_side_effect)

    enabled_gateways = await BillingService.list_gateways(db, only_enabled=True)
    assert [g.gateway_code for g in enabled_gateways] == ["payos", "vietcombank"]

    user = _make_user()
    for disabled_gw in ("vnpay", "momo", "zalopay", "viettel_money"):
        with pytest.raises(AppException) as exc:
            await BillingService.create_order(
                db,
                user=user,
                req=CreateOrderRequest(plan_code="monthly_premium", gateway_code=disabled_gw),
            )
        assert exc.value.code == "GATEWAY_DISABLED"
        assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_cr_cp_002_a_wrong_amount_or_reference_marks_mismatch_and_blocks_activation() -> None:
    now = datetime.now(UTC)
    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261214-11223344",
        user_id=uuid.uuid4(),
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference="COS11223344",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    item = ReconciliationItem(
        id=uuid.uuid4(),
        order_id=order.id,
        gateway_code="vietcombank",
        expected_amount_vnd=99000,
        expected_reference="COS11223344",
        beneficiary_matched=False,
        status="pending",
        created_at=now,
        updated_at=now,
    )
    finance = _make_finance_ctx()

    db = MagicMock()
    db.add = MagicMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[item, None, order, "buyer@careeros.ai"])

    res = await BillingService.verify_reconciliation(
        db,
        actor=finance,
        item_id=item.id,
        req=ReconciliationVerifyRequest(
            bank_txn_id="VCB-FT-9991",
            received_amount_vnd=50000,  # Wrong amount!
            received_reference="COSWRONGREF",  # Wrong reference!
            beneficiary_matched=True,
        ),
    )
    assert res.status == "mismatch"
    assert res.mismatch_reason is not None
    assert "Amount mismatch" in res.mismatch_reason
    assert "Reference mismatch" in res.mismatch_reason
    assert order.status == "pending"

    # Attempting to approve a mismatched reconciliation MUST be blocked (409)
    db.scalar = AsyncMock(side_effect=[item, order])
    with pytest.raises(AppException) as exc:
        await BillingService.approve_reconciliation(db, actor=finance, item_id=item.id)
    assert exc.value.code == "RECONCILIATION_NOT_MATCHED"
    assert exc.value.status_code == 409
    assert order.status == "pending"


@pytest.mark.asyncio
async def test_cr_cp_002_b_duplicate_reconciliation_approval_is_idempotent() -> None:
    now = datetime.now(UTC)
    plan = _make_published_plan("monthly_premium", 99000)
    buyer_id = uuid.uuid4()
    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261214-55667788",
        user_id=buyer_id,
        plan_version_id=plan.id,
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference="COS55667788",
        status="pending",
        created_at=now,
        updated_at=now,
    )
    attempt = PaymentAttempt(
        id=uuid.uuid4(),
        order_id=order.id,
        gateway_code="vietcombank",
        idempotency_key="idem-test-1",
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
        bank_txn_id="VCB-FT-7777",
        expected_amount_vnd=99000,
        received_amount_vnd=99000,
        expected_reference="COS55667788",
        received_reference="CHUYEN KHOAN COS55667788",
        beneficiary_matched=True,
        status="matched",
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
        expires_at=None,
        created_at=now,
        updated_at=now,
    )
    finance = _make_finance_ctx()

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(
        side_effect=[
            item,  # lookup item
            order,  # lock order
            plan,  # lookup plan_version
            attempt,  # lookup attempt
            sub,  # lock subscription
            None,  # existing legacy Payment check
            order,  # _map_reconciliation -> order
            "buyer@careeros.ai",  # _map_reconciliation -> email
        ]
    )

    first = await BillingService.approve_reconciliation(
        db, actor=finance, item_id=item.id, note="Verified on VCB statement"
    )
    assert first.status == "approved"
    assert order.status == "paid"
    assert attempt.status == "succeeded"
    assert sub.billing_tier == "monthly_premium"
    first_expiry = sub.expires_at
    assert first_expiry is not None

    # Replay approval on already-paid order: MUST be idempotent and NOT extend expiry again
    db.commit.reset_mock()
    db.scalar = AsyncMock(side_effect=[item, order, order, "buyer@careeros.ai"])
    replay = await BillingService.approve_reconciliation(
        db, actor=finance, item_id=item.id, note="Duplicate click"
    )
    assert replay.status == "approved"
    assert sub.expires_at == first_expiry
    db.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_refund_paid_order_downgrades_subscription_and_audits() -> None:
    now = datetime.now(UTC)
    buyer_id = uuid.uuid4()
    order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261214-REFUND01",
        user_id=buyer_id,
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference="COSREFUND01",
        status="paid",
        paid_at=now,
        created_at=now,
        updated_at=now,
    )
    attempt = PaymentAttempt(
        id=uuid.uuid4(),
        order_id=order.id,
        gateway_code="vietcombank",
        idempotency_key="idem-ref-1",
        amount_vnd=99000,
        status="succeeded",
        bank_snapshot={},
        created_at=now,
        updated_at=now,
    )
    rec = ReconciliationItem(
        id=uuid.uuid4(),
        order_id=order.id,
        payment_attempt_id=attempt.id,
        gateway_code="vietcombank",
        expected_amount_vnd=99000,
        expected_reference="COSREFUND01",
        beneficiary_matched=True,
        status="approved",
        created_at=now,
        updated_at=now,
    )
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=buyer_id,
        plan="premium",
        billing_tier="monthly_premium",
        status="active",
        ai_quota_limit=None,
        started_at=now,
        expires_at=now,
        created_at=now,
        updated_at=now,
    )
    finance = _make_finance_ctx()

    db = MagicMock()
    db.add = MagicMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[order, attempt, rec, None, sub])

    res = await BillingService.refund_order(
        db,
        actor=finance,
        order_id=order.id,
        req=RefundOrderRequest(reason="Customer requested cancellation within 24h"),
    )
    assert res.status == "refunded"
    assert attempt.status == "refunded"
    assert rec.status == "refunded"
    assert sub.billing_tier == "free"
    assert sub.ai_quota_limit == 5
    db.commit.assert_awaited_once()
