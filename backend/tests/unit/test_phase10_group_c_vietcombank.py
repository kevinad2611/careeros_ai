import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext
from app.modules.auth.models import User
from app.modules.billing.models import Order, PaymentAttempt, ReconciliationItem
from app.modules.billing.schemas import RefundOrderRequest
from app.modules.billing.service import BillingService


def _make_finance_ctx(email: str = "maker@careeros.ai") -> AdminContext:
    user = User(id=uuid.uuid4(), email=email, full_name=email, is_active=True)
    return AdminContext(
        user=user,
        roles=frozenset({"finance_admin"}),
        permissions=frozenset({"payments:read", "payments:reconcile", "payments:refund"}),
    )


def _make_order_and_item(
    *,
    amount_vnd: int = 99000,
    ref: str = "COS11223344",
    order_status: str = "pending",
    expires_delta_minutes: int = 30,
) -> tuple[Order, ReconciliationItem]:
    now = datetime.now(UTC)
    order = Order(
        id=uuid.uuid4(),
        order_code=f"ORD-20261215-{ref[-6:]}",
        user_id=uuid.uuid4(),
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=amount_vnd,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference=ref,
        status=order_status,
        expires_at=now + timedelta(minutes=expires_delta_minutes),
        created_at=now,
        updated_at=now,
    )
    item = ReconciliationItem(
        id=uuid.uuid4(),
        order_id=order.id,
        gateway_code="vietcombank",
        expected_amount_vnd=amount_vnd,
        expected_reference=ref,
        beneficiary_matched=False,
        status="pending",
        created_at=now,
        updated_at=now,
    )
    return order, item


@pytest.mark.asyncio
async def test_c3_statement_csv_covers_exact_wrong_amount_wrong_ref_missing_duplicate_late() -> (
    None
):
    """Covers C3 Scenarios 1, 2, 3, 4, 5, 6 in one realistic Vietcombank CSV batch."""
    maker = _make_finance_ctx("maker@careeros.ai")

    order_ok, item_ok = _make_order_and_item(amount_vnd=99000, ref="COSOK111111")
    order_amt, item_amt = _make_order_and_item(amount_vnd=99000, ref="COSAMT22222")
    order_late, item_late = _make_order_and_item(
        amount_vnd=99000,
        ref="COSLATE3333",
        order_status="expired",
        expires_delta_minutes=-10,
    )

    csv_content = (
        b"bank_txn_id,amount_vnd,description,beneficiary_matched\n"
        b"FT001,99000,CHUYEN KHOAN COSOK111111,true\n"  # 1. Exact match -> matched (awaits Step 2)
        b"FT002,50000,CHUYEN KHOAN COSAMT22222,true\n"  # 2. Wrong amount -> mismatch
        b"FT003,99000,CHUYEN KHOAN KHONG CO MA,true\n"  # 3. Wrong/missing ref -> unmatched
        b",99000,MISSING TXN ID,true\n"  # 4. Missing info -> invalid_skipped
        b"FT001,99000,DUPLICATE IN BATCH COSOK111111,true\n"  # 5a. Duplicate in batch
        b"FT_ALREADY_DB,99000,COSOK111111,true\n"  # 5b. Duplicate already in DB
        b"FT006,99000,CHUYEN CHAM COSLATE3333,true\n"  # 6. Late payment -> mismatch
    )

    existing_db_txn = ReconciliationItem(
        id=uuid.uuid4(),
        order_id=uuid.uuid4(),
        gateway_code="vietcombank",
        bank_txn_id="FT_ALREADY_DB",
        expected_amount_vnd=99000,
        expected_reference="COSOLD99999",
        beneficiary_matched=True,
        status="approved",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    db = MagicMock()
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(
        side_effect=[
            # Row 1 (FT001): existing_txn=None, item=item_ok, order=order_ok
            None,
            item_ok,
            order_ok,
            # Row 2 (FT002): existing_txn=None, item=item_amt, order=order_amt
            None,
            item_amt,
            order_amt,
            # Row 3 (FT003): existing_txn=None (no COS ref -> unmatched before item lookup)
            None,
            # Row 4: invalid_skipped before DB
            # Row 5a (FT001): duplicate_skipped in batch before DB
            # Row 5b (FT_ALREADY_DB): existing_txn found -> duplicate_skipped
            existing_db_txn,
            # Row 6 (FT006): existing_txn=None, item=item_late, order=order_late
            None,
            item_late,
            order_late,
        ]
    )

    summary = await BillingService.import_bank_statement_csv(
        db,
        actor=maker,
        filename="vcb_statement_20261215.csv",
        raw_bytes=csv_content,
    )

    assert summary.total_rows == 7
    assert summary.matched_count == 1
    assert summary.mismatch_count == 2  # wrong amount + late payment
    assert summary.unmatched_count == 1
    assert summary.invalid_count == 1
    assert summary.duplicate_count == 2

    # Exact match is ONLY Step-1 matched (NOT paid yet — still needs Checker!)
    assert item_ok.status == "matched"
    assert item_ok.submitted_by == maker.user.id
    assert order_ok.status == "pending"

    # Wrong amount & Late payment both routed to mismatch queue
    assert item_amt.status == "mismatch"
    assert "Amount mismatch" in (item_amt.mismatch_reason or "")
    assert item_late.status == "mismatch"
    assert "Late payment" in (item_late.mismatch_reason or "")


@pytest.mark.asyncio
async def test_c3_scenario_7_expired_order_auto_transitions_on_status_check() -> None:
    """Scenario 7: Pending order past expires_at auto-transitions to 'expired'."""
    now = datetime.now(UTC)
    buyer = User(id=uuid.uuid4(), email="buyer@careeros.ai", full_name="Buyer", is_active=True)
    expired_order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261215-EXP001",
        user_id=buyer.id,
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference="COSEXP0001",
        status="pending",
        expires_at=now - timedelta(minutes=5),
        created_at=now - timedelta(minutes=35),
        updated_at=now - timedelta(minutes=35),
    )
    attempt = PaymentAttempt(
        id=uuid.uuid4(),
        order_id=expired_order.id,
        gateway_code="vietcombank",
        idempotency_key="idem-exp-1",
        amount_vnd=99000,
        status="pending",
        bank_snapshot={},
        created_at=now - timedelta(minutes=35),
        updated_at=now - timedelta(minutes=35),
    )

    db = MagicMock()
    db.commit = AsyncMock()
    db.scalar = AsyncMock(side_effect=[expired_order, attempt])

    res = await BillingService.get_user_order(db, user=buyer, order_id=expired_order.id)
    assert res.status == "expired"
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_c3_scenario_8_double_refund_blocked_with_409() -> None:
    """Scenario 8: Refunding an already-refunded order is strictly blocked (409)."""
    now = datetime.now(UTC)
    finance = _make_finance_ctx("finance@careeros.ai")
    refunded_order = Order(
        id=uuid.uuid4(),
        order_code="ORD-20261215-REF002",
        user_id=uuid.uuid4(),
        plan_version_id=uuid.uuid4(),
        plan_code="monthly_premium",
        amount_vnd=99000,
        currency="VND",
        gateway_code="vietcombank",
        payment_reference="COSREF0002",
        status="refunded",
        created_at=now,
        updated_at=now,
    )
    db = MagicMock()
    db.scalar = AsyncMock(return_value=refunded_order)

    with pytest.raises(AppException) as exc:
        await BillingService.refund_order(
            db,
            actor=finance,
            order_id=refunded_order.id,
            req=RefundOrderRequest(reason="Duplicate refund attempt"),
        )
    assert exc.value.code == "ORDER_NOT_REFUNDABLE"
    assert exc.value.status_code == 409
