"""Phase 10 Group E — AI FinOps (E1 Unified Quota Ledger, E2 AI Ops API, E3 20%/25% Alerts)."""

import uuid
from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.admin.service import AdminService
from app.modules.ai_gateway.models import AIUsageLog
from app.modules.catalog.quota_ledger import (
    commit_quota_reservation,
    release_quota_reservation,
    reserve_ai_quota_idempotent,
)
from app.modules.subscription.models import Subscription
from app.modules.subscription.quota import current_billing_month_utc, enforce_ai_quota_for_user


@pytest.mark.asyncio
async def test_e1_unified_quota_ledger_idempotent_and_release() -> None:
    """E1: Replay same key without double-charge; block over-limit; release/commit cleanly."""
    now = datetime.now(UTC)
    user_id = uuid.uuid4()
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="free",
        billing_tier="free",
        status="active",
        ai_quota_limit=1,
        started_at=now,
    )

    # 1. Reserve 1st unit cleanly
    db1 = MagicMock()
    db1.add = MagicMock()
    db1.flush = AsyncMock()
    db1.scalar = AsyncMock(side_effect=[None, sub, 0, 0])
    res1, replayed1 = await reserve_ai_quota_idempotent(
        db1, user_id, feature="/api/v1/resume/analyze", idempotency_key="retry-key-1"
    )
    assert res1 is not None and replayed1 is False
    assert res1.status == "reserved"

    # 2. Retry with identical idempotency_key -> replayed, no second deduction
    db2 = MagicMock()
    db2.scalar = AsyncMock(return_value=res1)
    res_dup, replayed_dup = await reserve_ai_quota_idempotent(
        db2, user_id, feature="/api/v1/resume/analyze", idempotency_key="retry-key-1"
    )
    assert replayed_dup is True
    assert res_dup is res1

    # 3. Over-limit (0 succeeded + 1 in-flight reserved >= limit 1) -> 402 AI_QUOTA_EXCEEDED
    db3 = MagicMock()
    db3.scalar = AsyncMock(side_effect=[None, sub, 0, 1])
    with pytest.raises(AppException) as exc_info:
        await reserve_ai_quota_idempotent(
            db3, user_id, feature="/api/v1/resume/analyze", idempotency_key="retry-key-2"
        )
    assert exc_info.value.code == "AI_QUOTA_EXCEEDED"
    assert exc_info.value.status_code == 402

    # 4. Unified enforce_ai_quota_for_user also blocks when used+reserved >= limit
    db_enforce = MagicMock()
    db_enforce.scalar = AsyncMock(side_effect=[sub, 1])
    with pytest.raises(AppException) as exc_enforce:
        await enforce_ai_quota_for_user(db_enforce, user_id)
    assert exc_enforce.value.code == "AI_QUOTA_EXCEEDED"

    # 5. Release on handler failure frees slot; commit on success marks committed
    await release_quota_reservation(db1, res1)
    assert res1.status == "released"

    res1.status = "reserved"
    await commit_quota_reservation(db1, res1)
    assert res1.status == "committed"


@pytest.mark.asyncio
async def test_e2_e3_ai_ops_summary_kpis_and_cost_alerts() -> None:
    """E2 & E3: Exact KPIs, model/feature breakdown, and 20% warning / 25% escalation alerts."""
    now = datetime.now(UTC)
    month_key = current_billing_month_utc()
    u1, u2 = uuid.uuid4(), uuid.uuid4()

    logs = [
        AIUsageLog(
            id=uuid.uuid4(),
            user_id=u1,
            feature="resume_analysis",
            provider="openai",
            model="gpt-5",
            fallback_used=False,
            tokens=2000,
            prompt_tokens=1200,
            completion_tokens=800,
            cost=Decimal("0.600000"),
            latency_ms=1200,
            status="succeeded",
            billing_month=month_key,
            billable=True,
            created_at=now,
        ),
        AIUsageLog(
            id=uuid.uuid4(),
            user_id=u2,
            feature="interview_coach",
            provider="anthropic",
            model="claude-sonnet",
            fallback_used=True,
            tokens=1000,
            prompt_tokens=600,
            completion_tokens=400,
            cost=Decimal("0.280000"),
            latency_ms=2400,
            status="failed",
            billing_month=month_key,
            billable=False,
            created_at=now,
        ),
    ]

    def _mock_db(revenue_vnd: int) -> MagicMock:
        db = MagicMock()
        scalars_result = MagicMock()
        scalars_result.all.return_value = logs
        db.scalars = AsyncMock(return_value=scalars_result)
        db.scalar = AsyncMock(return_value=revenue_vnd)
        return db

    # Case 1: Revenue = 200,000 VND; Cost = $0.88 * 25,000 = 22,000 VND (11% -> OK)
    res_ok = await AdminService.get_ai_ops_summary(_mock_db(200_000), billing_month=month_key)
    assert res_ok.total_requests == 2
    assert res_ok.succeeded_requests == 1
    assert res_ok.failed_requests == 1
    assert res_ok.active_ai_users == 2
    assert res_ok.total_tokens == 3000
    assert res_ok.error_rate_pct == 50.0
    assert res_ok.fallback_rate_pct == 50.0
    assert res_ok.avg_latency_ms == 1800
    assert len(res_ok.by_model) == 2
    assert len(res_ok.by_feature) == 2
    assert res_ok.cost_to_revenue_pct == 11.0
    assert res_ok.cost_alerts[0].level == "ok"
    assert res_ok.cost_alerts[0].auto_action_disabled is True

    # Case 2: Revenue = 100,000 VND; Cost = 22,000 VND (22% -> WARNING >= 20%)
    res_warn = await AdminService.get_ai_ops_summary(_mock_db(100_000), billing_month=month_key)
    assert res_warn.cost_to_revenue_pct == 22.0
    assert res_warn.cost_alerts[0].level == "warning"
    assert res_warn.cost_alerts[0].threshold_pct == 20
    assert res_warn.cost_alerts[0].auto_action_disabled is True

    # Case 3: Revenue = 80,000 VND; Cost = 22,000 VND (27.5% -> ESCALATION >= 25%)
    res_esc = await AdminService.get_ai_ops_summary(_mock_db(80_000), billing_month=month_key)
    assert res_esc.cost_to_revenue_pct == 27.5
    assert res_esc.cost_alerts[0].level == "escalation"
    assert res_esc.cost_alerts[0].threshold_pct == 25
    assert res_esc.cost_alerts[0].auto_action_disabled is True
