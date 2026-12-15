"""Phase 10 Group F — Revenue Analytics & Finance CSV Export (Asia/Ho_Chi_Minh)."""

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.modules.admin.service import AdminService
from app.modules.billing.models import Order
from app.modules.subscription.models import Subscription


@pytest.mark.asyncio
async def test_f1_revenue_analytics_excludes_pending_refund_and_14d_from_mrr() -> None:
    """Group F: Pending/Refunded excluded from net cash; 14-day job_hunt_pass excluded from MRR."""
    # Fixed reporting month: 2026-12 (HCM)
    month_key = "2026-12"
    paid_ts = datetime(2026, 12, 5, 3, 0, tzinfo=UTC)  # 2026-12-05 10:00+07:00
    future_exp = datetime.now(UTC) + timedelta(days=20)
    churned_exp = datetime(2026, 12, 10, 0, 0, tzinfo=UTC)
    plan_ver_id = uuid.uuid4()

    orders = [
        # 1. Paid Monthly Premium (99k) -> counts in Cash, Recognized, AND MRR
        Order(
            id=uuid.uuid4(),
            order_code="ORD-1",
            user_id=uuid.uuid4(),
            plan_version_id=plan_ver_id,
            plan_code="monthly_premium",
            amount_vnd=99_000,
            currency="VND",
            gateway_code="vietcombank",
            payment_reference="COS111111",
            status="paid",
            paid_at=paid_ts,
            created_at=paid_ts,
        ),
        # 2. Paid 14-day Job Hunt Pass (49k) -> counts in Cash & Recognized, NEVER in MRR!
        Order(
            id=uuid.uuid4(),
            order_code="ORD-2",
            user_id=uuid.uuid4(),
            plan_version_id=plan_ver_id,
            plan_code="job_hunt_pass",
            amount_vnd=49_000,
            currency="VND",
            gateway_code="vietcombank",
            payment_reference="COS222222",
            status="paid",
            paid_at=paid_ts,
            created_at=paid_ts,
        ),
        # 3. Pending Professional (299k) -> NEVER counted in revenue!
        Order(
            id=uuid.uuid4(),
            order_code="ORD-3",
            user_id=uuid.uuid4(),
            plan_version_id=plan_ver_id,
            plan_code="professional",
            amount_vnd=299_000,
            currency="VND",
            gateway_code="vietcombank",
            payment_reference="COS333333",
            status="pending",
            created_at=paid_ts,
        ),
        # 4. Refunded Monthly Premium (99k) -> NEVER counted in cash_collected; in refund_amount_vnd
        Order(
            id=uuid.uuid4(),
            order_code="ORD-4",
            user_id=uuid.uuid4(),
            plan_version_id=plan_ver_id,
            plan_code="monthly_premium",
            amount_vnd=99_000,
            currency="VND",
            gateway_code="vietcombank",
            payment_reference="COS444444",
            status="refunded",
            created_at=paid_ts,
        ),
        # 5. Expired order -> lowers payment_success_rate_pct (2 paid / 3 terminal = 66.67%)
        Order(
            id=uuid.uuid4(),
            order_code="ORD-5",
            user_id=uuid.uuid4(),
            plan_version_id=plan_ver_id,
            plan_code="monthly_premium",
            amount_vnd=99_000,
            currency="VND",
            gateway_code="vietcombank",
            payment_reference="COS555555",
            status="expired",
            created_at=paid_ts,
        ),
    ]

    subs = [
        # Active monthly_premium -> +99k MRR
        Subscription(
            id=uuid.uuid4(),
            user_id=uuid.uuid4(),
            plan="premium",
            billing_tier="monthly_premium",
            status="active",
            expires_at=future_exp,
            started_at=paid_ts,
            updated_at=paid_ts,
        ),
        # Active 14-day job_hunt_pass -> active paid user, +0 MRR!
        Subscription(
            id=uuid.uuid4(),
            user_id=uuid.uuid4(),
            plan="premium",
            billing_tier="job_hunt_pass",
            status="active",
            expires_at=future_exp,
            started_at=paid_ts,
            updated_at=paid_ts,
        ),
        # Churned monthly_premium in Dec 2026 -> counts in churn, +0 MRR
        Subscription(
            id=uuid.uuid4(),
            user_id=uuid.uuid4(),
            plan="premium",
            billing_tier="monthly_premium",
            status="expired",
            expires_at=churned_exp,
            started_at=paid_ts - timedelta(days=30),
            updated_at=churned_exp,
        ),
    ]

    db = MagicMock()
    orders_res = MagicMock()
    orders_res.all.return_value = orders
    subs_res = MagicMock()
    subs_res.all.return_value = subs
    db.scalars = AsyncMock(side_effect=[orders_res, subs_res])
    db.scalar = AsyncMock(return_value=10)  # 10 total active users

    res = await AdminService.get_revenue_analytics(db, billing_month=month_key)

    assert res.display_timezone == "Asia/Ho_Chi_Minh"
    # Cash collected = 99k + 49k = 148k (excludes 299k pending & 99k refunded)
    assert res.cash_collected_vnd == 148_000
    assert res.refund_amount_vnd == 99_000
    assert res.pending_amount_vnd == 299_000
    # MRR = ONLY 99k (excludes 49k 14-day job_hunt_pass!)
    assert res.mrr_vnd == 99_000
    assert res.active_paid_users == 2
    assert res.active_recurring_users == 1
    assert res.paid_conversion_pct == 20.0
    assert res.payment_success_rate_pct == 66.67
    assert res.subscription_churn_pct == 33.33
    # Recognized revenue > 0 and <= cash_collected (14d pass fully in Dec + prorated 30d)
    assert 49_000 < res.recognized_revenue_vnd <= 148_000


@pytest.mark.asyncio
async def test_f2_finance_csv_export_uses_hcm_timezone_and_utc_trace() -> None:
    """Group F: Finance CSV export reconciles ledger with Asia/Ho_Chi_Minh (+07:00) & UTC."""
    paid_ts = datetime(2026, 12, 5, 3, 0, tzinfo=UTC)  # 10:00+07:00
    orders = [
        Order(
            id=uuid.uuid4(),
            order_code="ORD-CSV-1",
            user_id=uuid.uuid4(),
            plan_version_id=uuid.uuid4(),
            plan_code="job_hunt_pass",
            amount_vnd=49_000,
            currency="VND",
            gateway_code="vietcombank",
            payment_reference="COSCSV001",
            status="paid",
            paid_at=paid_ts,
            created_at=paid_ts,
        ),
    ]
    db = MagicMock()
    orders_res = MagicMock()
    orders_res.all.return_value = orders
    db.scalars = AsyncMock(return_value=orders_res)

    filename, csv_body = await AdminService.export_revenue_ledger_csv(db, billing_month="2026-12")
    assert filename == "careeros-finance-ledger-2026-12.csv"
    assert "ORD-CSV-1" in csv_body
    # 14-day pass: YES cash collected, NO MRR
    assert ",YES,NO," in csv_body
    # Asia/Ho_Chi_Minh (+07:00) and UTC (+00:00) both present
    assert "2026-12-05T10:00:00+07:00" in csv_body
    assert "2026-12-05T03:00:00+00:00" in csv_body
