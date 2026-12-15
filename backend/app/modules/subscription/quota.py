import uuid
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, Request, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import AppException
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.ai_gateway.models import AIUsageLog
from app.modules.subscription.models import Subscription
from app.modules.subscription.schemas import EntitlementsSummary, SubscriptionTier


def current_billing_month_utc() -> str:
    return datetime.now(UTC).strftime("%Y-%m")


def resolve_active_tier(
    subscription: Subscription | None,
    *,
    now: datetime | None = None,
) -> SubscriptionTier:
    """Resolve effective tier (`free` | `job_hunt_pass` | `monthly_premium` | `professional`)."""
    if subscription is None or subscription.status != "active":
        return SubscriptionTier.FREE
    current_time = now or datetime.now(UTC)
    if subscription.plan != "premium":
        return SubscriptionTier.FREE
    if subscription.expires_at is not None and subscription.expires_at <= current_time:
        return SubscriptionTier.FREE

    raw_tier = getattr(subscription, "billing_tier", None)
    if raw_tier == SubscriptionTier.JOB_HUNT_PASS.value:
        return SubscriptionTier.JOB_HUNT_PASS
    if raw_tier == SubscriptionTier.PROFESSIONAL.value:
        return SubscriptionTier.PROFESSIONAL
    return SubscriptionTier.MONTHLY_PREMIUM


def get_tier_entitlements(
    tier: SubscriptionTier,
    *,
    quota_bypassed: bool = False,
) -> EntitlementsSummary:
    if tier == SubscriptionTier.PROFESSIONAL:
        return EntitlementsSummary(
            unlimited_ai=True,
            bilingual_portfolio=True,
            custom_domain=True,
            portfolio_analytics=True,
            priority_ai_gateway=True,
            linkedin_import=True,
            learning_recommendations=True,
            salary_intelligence=True,
            career_analytics_full=True,
            leadership_voice_interview=True,
            executive_salary_forecast=True,
            executive_career_report=True,
            executive_intelligence=True,
            max_portfolios=2,
        )
    if tier == SubscriptionTier.MONTHLY_PREMIUM:
        return EntitlementsSummary(
            unlimited_ai=True,
            bilingual_portfolio=True,
            custom_domain=True,
            portfolio_analytics=True,
            priority_ai_gateway=True,
            linkedin_import=True,
            learning_recommendations=True,
            salary_intelligence=True,
            career_analytics_full=True,
            leadership_voice_interview=False,
            executive_salary_forecast=False,
            executive_career_report=False,
            executive_intelligence=False,
            max_portfolios=2,
        )
    if tier == SubscriptionTier.JOB_HUNT_PASS:
        return EntitlementsSummary(
            unlimited_ai=True,
            bilingual_portfolio=False,
            custom_domain=False,
            portfolio_analytics=False,
            priority_ai_gateway=False,
            linkedin_import=False,
            learning_recommendations=False,
            salary_intelligence=False,
            career_analytics_full=False,
            leadership_voice_interview=False,
            executive_salary_forecast=False,
            executive_career_report=False,
            executive_intelligence=False,
            max_portfolios=1,
        )
    return EntitlementsSummary(
        unlimited_ai=quota_bypassed,
        bilingual_portfolio=False,
        custom_domain=False,
        portfolio_analytics=False,
        priority_ai_gateway=False,
        linkedin_import=False,
        learning_recommendations=False,
        salary_intelligence=False,
        career_analytics_full=False,
        leadership_voice_interview=False,
        executive_salary_forecast=False,
        executive_career_report=False,
        executive_intelligence=False,
        max_portfolios=1,
    )


async def get_user_tier_and_entitlements(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> tuple[SubscriptionTier, EntitlementsSummary]:
    settings = get_settings()
    subscription = await db.scalar(select(Subscription).where(Subscription.user_id == user_id))
    tier = resolve_active_tier(subscription)
    entitlements = get_tier_entitlements(tier, quota_bypassed=settings.is_ai_quota_bypassed)
    return tier, entitlements


async def require_entitlement(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    flag: str,
    required_tier: SubscriptionTier,
    message: str,
) -> tuple[SubscriptionTier, EntitlementsSummary]:
    """Enforce plan-level feature entitlement, raising HTTP 402 with an explicit tier code."""
    tier, entitlements = await get_user_tier_and_entitlements(db, user_id)
    if not bool(getattr(entitlements, flag, False)):
        error_code = (
            "FEATURE_REQUIRES_PROFESSIONAL"
            if required_tier == SubscriptionTier.PROFESSIONAL
            else "FEATURE_REQUIRES_PREMIUM"
        )
        raise AppException(
            code=error_code,
            message=message,
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
        )
    return tier, entitlements


async def count_monthly_ai_usage(
    db: AsyncSession,
    user_id: uuid.UUID,
    billing_month: str | None = None,
) -> int:
    """Count real billable AI invocations succeeded in the given UTC billing month."""
    month = billing_month or current_billing_month_utc()
    count = await db.scalar(
        select(func.count(AIUsageLog.id)).where(
            AIUsageLog.user_id == user_id,
            AIUsageLog.billing_month == month,
            AIUsageLog.status == "succeeded",
            AIUsageLog.billable.is_(True),
        )
    )
    return int(count or 0)


async def enforce_ai_quota_for_user(db: AsyncSession, user_id: uuid.UUID) -> None:
    from app.modules.catalog.models import QuotaReservation

    settings = get_settings()
    if settings.is_ai_quota_bypassed:
        return
    subscription = await db.scalar(
        select(Subscription).where(Subscription.user_id == user_id)
    )
    tier = resolve_active_tier(subscription)
    if tier in (
        SubscriptionTier.JOB_HUNT_PASS,
        SubscriptionTier.MONTHLY_PREMIUM,
        SubscriptionTier.PROFESSIONAL,
    ):
        return

    base_limit = (
        subscription.ai_quota_limit
        if subscription is not None and subscription.ai_quota_limit is not None
        else settings.free_monthly_ai_quota
    )
    bonus = int(getattr(subscription, "bonus_ai_credits", 0) or 0) if subscription else 0
    limit = base_limit + bonus
    month = current_billing_month_utc()
    used_and_reserved = int(
        (
            await db.scalar(
                select(
                    select(func.count(AIUsageLog.id))
                    .where(
                        AIUsageLog.user_id == user_id,
                        AIUsageLog.billing_month == month,
                        AIUsageLog.status == "succeeded",
                        AIUsageLog.billable.is_(True),
                    )
                    .scalar_subquery()
                    + select(func.coalesce(func.sum(QuotaReservation.units), 0))
                    .where(
                        QuotaReservation.user_id == user_id,
                        QuotaReservation.billing_month == month,
                        QuotaReservation.status == "reserved",
                    )
                    .scalar_subquery()
                )
            )
        )
        or 0
    )
    if used_and_reserved >= limit:
        raise AppException(
            code="AI_QUOTA_EXCEEDED",
            message=(
                f"Bạn đã sử dụng hết {limit}/{limit} lượt AI miễn phí trong tháng này. "
                "Nâng cấp Gói Săn việc Ngắn hạn (49.000 VNĐ/14 ngày), Premium Tháng "
                "(99.000 VNĐ/30 ngày) hoặc Professional (299.000 VNĐ/30 ngày) "
                "để dùng AI không giới hạn."
            ),
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
        )


async def require_ai_quota(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AsyncGenerator[None, None]:
    """Unified concurrency-safe, retry-safe AI quota dependency (Phase 10 Group E1).

    Reserves quota via `quota_ledger.reserve_ai_quota_idempotent` (`SELECT ... FOR UPDATE`),
    commits on handler success, and releases on unhandled error so failed calls never burn quota.
    """
    from app.modules.auth.service import AuthService
    from app.modules.catalog.quota_ledger import (
        commit_quota_reservation,
        release_quota_reservation,
        reserve_ai_quota_idempotent,
    )

    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    if not isinstance(db, AsyncSession):
        await enforce_ai_quota_for_user(db, user.id)
        yield
        return

    idem_key = (
        request.headers.get("Idempotency-Key")
        or request.headers.get("X-Idempotency-Key")
        or f"req:{uuid.uuid4()}"
    ).strip()[:120]
    feature = request.url.path[:64]

    reservation, _is_replayed = await reserve_ai_quota_idempotent(
        db,
        user.id,
        feature=feature,
        idempotency_key=idem_key,
        units=1,
    )
    try:
        yield
    except Exception:
        if reservation is not None:
            await release_quota_reservation(db, reservation)
            await db.commit()
        raise
    else:
        if reservation is not None:
            await commit_quota_reservation(db, reservation)
            await db.commit()
