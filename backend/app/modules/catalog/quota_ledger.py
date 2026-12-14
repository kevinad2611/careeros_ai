"""Concurrency-safe, idempotent AI quota reservation ledger (CP-2.2 / CP-T07).

Prevents double-deduction on retried HTTP requests and prevents over-limit execution
under parallel bursts by serializing per-user reservations with SELECT ... FOR UPDATE.
"""

import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.modules.ai_gateway.models import AIUsageLog
from app.modules.catalog.models import QuotaReservation
from app.modules.subscription.models import Subscription
from app.modules.subscription.quota import current_billing_month_utc, resolve_active_tier
from app.modules.subscription.schemas import SubscriptionTier


async def reserve_ai_quota_idempotent(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    feature: str,
    idempotency_key: str,
    units: int = 1,
) -> tuple[QuotaReservation | None, bool]:
    """Reserve quota atomically for a billable AI request.

    Returns `(reservation, is_replayed)`:
    - Paid tiers or dev-bypass return `(None, False)`.
    - If `idempotency_key` already exists for `user_id` (`reserved` or `committed`),
      returns `(existing, True)` without deducting a second unit.
    - Otherwise locks the user's `subscriptions` row (`FOR UPDATE`), checks remaining
      quota against both `ai_usage_logs` and active `reserved` rows, and inserts a new
      `QuotaReservation` or raises HTTP 402 `AI_QUOTA_EXCEEDED`.
    """
    settings = get_settings()
    if settings.is_ai_quota_bypassed:
        return None, False

    existing = await db.scalar(
        select(QuotaReservation).where(
            QuotaReservation.user_id == user_id,
            QuotaReservation.idempotency_key == idempotency_key,
            QuotaReservation.status.in_(("reserved", "committed")),
        )
    )
    if existing is not None:
        return existing, True

    subscription = await db.scalar(
        select(Subscription).where(Subscription.user_id == user_id).with_for_update()
    )
    tier = resolve_active_tier(subscription)
    if tier in (
        SubscriptionTier.JOB_HUNT_PASS,
        SubscriptionTier.MONTHLY_PREMIUM,
        SubscriptionTier.PROFESSIONAL,
    ):
        return None, False

    month = current_billing_month_utc()
    base_limit = (
        subscription.ai_quota_limit
        if subscription is not None and subscription.ai_quota_limit is not None
        else settings.free_monthly_ai_quota
    )
    bonus = int(getattr(subscription, "bonus_ai_credits", 0) or 0) if subscription else 0
    limit = base_limit + bonus

    succeeded_used = int(
        (
            await db.scalar(
                select(func.count(AIUsageLog.id)).where(
                    AIUsageLog.user_id == user_id,
                    AIUsageLog.billing_month == month,
                    AIUsageLog.status == "succeeded",
                    AIUsageLog.billable.is_(True),
                )
            )
        )
        or 0
    )
    in_flight_reserved = int(
        (
            await db.scalar(
                select(func.coalesce(func.sum(QuotaReservation.units), 0)).where(
                    QuotaReservation.user_id == user_id,
                    QuotaReservation.billing_month == month,
                    QuotaReservation.status == "reserved",
                )
            )
        )
        or 0
    )

    if succeeded_used + in_flight_reserved + units > limit:
        raise AppException(
            code="AI_QUOTA_EXCEEDED",
            message=(
                f"Bạn đã sử dụng hết {limit}/{limit} lượt AI miễn phí trong tháng này. "
                "Nâng cấp gói dịch vụ để tiếp tục sử dụng."
            ),
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
        )

    now = datetime.now(UTC)
    reservation = QuotaReservation(
        id=uuid.uuid4(),
        user_id=user_id,
        idempotency_key=idempotency_key,
        feature=feature,
        billing_month=month,
        units=units,
        status="reserved",
        created_at=now,
        updated_at=now,
    )
    db.add(reservation)
    await db.flush()
    return reservation, False


async def commit_quota_reservation(
    db: AsyncSession,
    reservation: QuotaReservation | None,
) -> None:
    if reservation is None or reservation.status == "committed":
        return
    reservation.status = "committed"
    reservation.updated_at = datetime.now(UTC)
    await db.flush()


async def release_quota_reservation(
    db: AsyncSession,
    reservation: QuotaReservation | None,
) -> None:
    if reservation is None or reservation.status != "reserved":
        return
    reservation.status = "released"
    reservation.updated_at = datetime.now(UTC)
    await db.flush()
