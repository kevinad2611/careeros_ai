import math
import uuid
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.modules.ai_gateway.models import AIUsageLog
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.subscription.gateways.momo import (
    create_momo_checkout_url,
    verify_momo_ipn_signature,
)
from app.modules.subscription.gateways.vnpay import (
    build_vnpay_checkout_url,
    verify_vnpay_signature,
)
from app.modules.subscription.models import Payment, Subscription
from app.modules.subscription.quota import (
    count_monthly_ai_usage,
    current_billing_month_utc,
    get_tier_entitlements,
    resolve_active_tier,
)
from app.modules.subscription.schemas import (
    AIUsageHistoryItem,
    BillingTier,
    CheckoutRequest,
    CheckoutResponse,
    DevCompletePaymentRequest,
    MomoWebhookPayload,
    PaymentGateway,
    PaymentHistoryItem,
    SubscriptionPlan,
    SubscriptionStatusResponse,
    SubscriptionTier,
    WebhookAckResponse,
)

PREMIUM_DURATION_DAYS = 30
PROFESSIONAL_DURATION_DAYS = 30
PROFESSIONAL_PRICE_VND = 299_000
JOB_HUNT_PASS_DURATION_DAYS = 14
JOB_HUNT_PASS_PRICE_VND = 49_000

_TIER_RANK: dict[SubscriptionTier, int] = {
    SubscriptionTier.FREE: 0,
    SubscriptionTier.JOB_HUNT_PASS: 1,
    SubscriptionTier.MONTHLY_PREMIUM: 2,
    SubscriptionTier.PROFESSIONAL: 3,
}


def _is_gateway_sandbox(gateway: PaymentGateway) -> bool:
    settings = get_settings()
    if settings.app_env != "development":
        return False
    if gateway == PaymentGateway.VNPAY:
        return not (settings.vnpay_tmn_code and settings.vnpay_hash_secret)
    return not (
        settings.momo_partner_code and settings.momo_access_key and settings.momo_secret_key
    )


class SubscriptionService:
    """Public service interface for SF-06 Subscription Management & Billing."""

    @staticmethod
    async def initialize_free_subscription(
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> Subscription:
        existing = await db.scalar(select(Subscription).where(Subscription.user_id == user_id))
        if existing is not None:
            return existing

        settings = get_settings()
        now = datetime.now(UTC)
        subscription = Subscription(
            id=uuid.uuid4(),
            user_id=user_id,
            plan="free",
            billing_tier=SubscriptionTier.FREE.value,
            status="active",
            ai_quota_limit=settings.free_monthly_ai_quota,
            started_at=now,
            created_at=now,
            updated_at=now,
        )
        db.add(subscription)
        await db.flush()
        return subscription

    @staticmethod
    async def get_user_plan(db: AsyncSession, user_id: uuid.UUID) -> str:
        subscription = await db.scalar(select(Subscription).where(Subscription.user_id == user_id))
        tier = resolve_active_tier(subscription)
        return "premium" if tier != SubscriptionTier.FREE else "free"

    @classmethod
    async def get_subscription_status(
        cls,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> SubscriptionStatusResponse:
        settings = get_settings()
        subscription = await cls.initialize_free_subscription(db, user_id)
        now = datetime.now(UTC)

        if (
            subscription.plan == "premium"
            and subscription.expires_at is not None
            and subscription.expires_at <= now
        ):
            subscription.plan = "free"
            subscription.billing_tier = SubscriptionTier.FREE.value
            subscription.status = "active"
            subscription.ai_quota_limit = settings.free_monthly_ai_quota
            subscription.updated_at = now
            await db.commit()

        billing_month = current_billing_month_utc()
        used = await count_monthly_ai_usage(db, user_id, billing_month)

        tier = resolve_active_tier(subscription, now=now)
        entitlements = get_tier_entitlements(tier, quota_bypassed=settings.is_ai_quota_bypassed)
        bonus_credits = int(getattr(subscription, "bonus_ai_credits", 0) or 0)
        is_paid = tier != SubscriptionTier.FREE
        is_unlimited = is_paid or settings.is_ai_quota_bypassed
        base_limit = subscription.ai_quota_limit or settings.free_monthly_ai_quota
        limit = None if is_unlimited else (base_limit + bonus_credits)
        remaining = None if limit is None else max(0, limit - used)

        days_remaining: int | None = None
        if is_paid and subscription.expires_at is not None:
            expires_utc = (
                subscription.expires_at
                if subscription.expires_at.tzinfo is not None
                else subscription.expires_at.replace(tzinfo=UTC)
            )
            delta_seconds = max(0.0, (expires_utc - now).total_seconds())
            days_remaining = max(1, math.ceil(delta_seconds / 86400))

        usage_rows_result = await db.scalars(
            select(AIUsageLog)
            .where(
                AIUsageLog.user_id == user_id,
                AIUsageLog.billing_month == billing_month,
                AIUsageLog.status == "succeeded",
                AIUsageLog.billable.is_(True),
            )
            .order_by(AIUsageLog.created_at.desc())
            .limit(20)
        )
        usage_rows = usage_rows_result.all() if usage_rows_result is not None else []

        payment_rows_result = await db.scalars(
            select(Payment)
            .where(Payment.user_id == user_id)
            .order_by(Payment.created_at.desc())
            .limit(10)
        )
        payment_rows = payment_rows_result.all() if payment_rows_result is not None else []

        sandbox_mode = settings.app_env == "development" and (
            _is_gateway_sandbox(PaymentGateway.VNPAY) or _is_gateway_sandbox(PaymentGateway.MOMO)
        )

        return SubscriptionStatusResponse(
            plan=SubscriptionPlan.PREMIUM if is_paid else SubscriptionPlan.FREE,
            billing_tier=tier,
            status=subscription.status,
            ai_quota_limit=limit,
            ai_quota_used=used,
            ai_quota_remaining=remaining,
            bonus_ai_credits=bonus_credits,
            is_quota_enforced=not settings.is_ai_quota_bypassed,
            sandbox_mode=sandbox_mode,
            billing_cycle_month=billing_month,
            started_at=subscription.started_at,
            expires_at=subscription.expires_at,
            days_remaining=days_remaining,
            entitlements=entitlements,
            recent_ai_usage=[
                AIUsageHistoryItem(
                    id=row.id,
                    feature=row.feature,
                    provider=row.provider,
                    model=row.model,
                    latency_ms=row.latency_ms,
                    created_at=row.created_at,
                )
                for row in usage_rows
            ],
            recent_payments=[
                PaymentHistoryItem(
                    payment_id=p.id,
                    gateway=p.gateway,
                    billing_tier=str(
                        (p.raw_payload or {}).get("billing_tier", BillingTier.MONTHLY_PREMIUM.value)
                    ),
                    duration_days=int(
                        (p.raw_payload or {}).get("duration_days", PREMIUM_DURATION_DAYS)
                    ),
                    amount=p.amount,
                    currency=p.currency,
                    status=p.status,
                    paid_at=p.paid_at,
                    created_at=p.created_at,
                )
                for p in payment_rows
            ],
        )

    @classmethod
    async def create_checkout(
        cls,
        db: AsyncSession,
        user: User,
        payload: CheckoutRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> CheckoutResponse:
        settings = get_settings()
        subscription = await cls.initialize_free_subscription(db, user.id)
        now = datetime.now(UTC)

        active_tier = resolve_active_tier(subscription, now=now)
        target_tier = SubscriptionTier(payload.billing_tier.value)
        if active_tier == SubscriptionTier.PROFESSIONAL:
            raise AppException(
                code="ALREADY_PREMIUM",
                message="Your account already has an active Professional subscription.",
                status_code=status.HTTP_409_CONFLICT,
            )
        if _TIER_RANK[target_tier] <= _TIER_RANK[active_tier]:
            if active_tier == SubscriptionTier.MONTHLY_PREMIUM:
                raise AppException(
                    code="ALREADY_PREMIUM",
                    message=(
                        "Your account already has an active Monthly Premium subscription. "
                        "You can upgrade to Professional (299,000 VND/month)."
                    ),
                    status_code=status.HTTP_409_CONFLICT,
                )
            raise AppException(
                code="ALREADY_ON_TIER",
                message=(
                    "Your current tier is already active. Please select a higher tier to upgrade."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )

        payment_id = uuid.uuid4()
        idempotency_key = f"{payload.gateway.value}_{payment_id.hex}"
        if payload.billing_tier == BillingTier.JOB_HUNT_PASS:
            amount = JOB_HUNT_PASS_PRICE_VND
            duration_days = JOB_HUNT_PASS_DURATION_DAYS
            order_info = "CareerOS AI Job-Hunt Pass 14 Days"
        elif payload.billing_tier == BillingTier.PROFESSIONAL:
            amount = PROFESSIONAL_PRICE_VND
            duration_days = PROFESSIONAL_DURATION_DAYS
            order_info = "CareerOS AI Professional 30 Days"
        else:
            amount = settings.premium_price_vnd
            duration_days = PREMIUM_DURATION_DAYS
            order_info = "CareerOS AI Monthly Premium 30 Days"

        sandbox_mode = _is_gateway_sandbox(payload.gateway)

        payment = Payment(
            id=payment_id,
            user_id=user.id,
            subscription_id=subscription.id,
            gateway=payload.gateway.value,
            idempotency_key=idempotency_key,
            amount=amount,
            currency="VND",
            status="pending",
            retry_count=0,
            raw_payload={
                "billing_tier": payload.billing_tier.value,
                "duration_days": duration_days,
                "sandbox_mode": sandbox_mode,
            },
            created_at=now,
            updated_at=now,
        )
        db.add(payment)
        await db.flush()

        resolved_return_url = payload.return_url or (
            settings.vnpay_return_url
            if payload.gateway == PaymentGateway.VNPAY
            else settings.momo_return_url
        )

        if sandbox_mode:
            sandbox_params = urlencode(
                {
                    "mode": "sandbox",
                    "payment_id": str(payment.id),
                    "gateway": payload.gateway.value,
                    "tier": payload.billing_tier.value,
                    "amount": str(amount),
                }
            )
            sep = "&" if "?" in resolved_return_url else "?"
            checkout_url = f"{resolved_return_url}{sep}{sandbox_params}"
        elif payload.gateway == PaymentGateway.VNPAY:
            checkout_url = build_vnpay_checkout_url(
                tmn_code=settings.vnpay_tmn_code,
                hash_secret=settings.vnpay_hash_secret,
                payment_url=settings.vnpay_payment_url,
                txn_ref=idempotency_key,
                amount_vnd=amount,
                return_url=resolved_return_url,
                ip_addr=ip_address or "127.0.0.1",
                order_info=order_info,
            )
        else:
            checkout_url = await create_momo_checkout_url(
                partner_code=settings.momo_partner_code,
                access_key=settings.momo_access_key,
                secret_key=settings.momo_secret_key,
                endpoint=settings.momo_endpoint,
                order_id=idempotency_key,
                request_id=str(payment_id),
                amount_vnd=amount,
                return_url=resolved_return_url,
                ipn_url=settings.momo_ipn_url,
                order_info=order_info,
            )

        await AuditService.log_event(
            db,
            action="payment.checkout_created",
            resource_type="payment",
            user_id=user.id,
            resource_id=payment.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "gateway": payload.gateway.value,
                "billing_tier": payload.billing_tier.value,
                "duration_days": duration_days,
                "amount": amount,
                "sandbox_mode": sandbox_mode,
            },
        )
        await db.commit()

        return CheckoutResponse(
            payment_id=payment.id,
            gateway=payload.gateway,
            billing_tier=payload.billing_tier,
            duration_days=duration_days,
            amount=amount,
            currency="VND",
            checkout_url=checkout_url,
            sandbox_mode=sandbox_mode,
            expires_at=now + timedelta(minutes=15),
        )

    @classmethod
    async def dev_complete_payment(
        cls,
        db: AsyncSession,
        user: User,
        payload: DevCompletePaymentRequest,
        *,
        ip_address: str | None = None,
    ) -> WebhookAckResponse:
        settings = get_settings()
        if settings.app_env != "development":
            raise AppException(
                code="FORBIDDEN_IN_ENVIRONMENT",
                message="Sandbox payment confirmation is only available in development.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        payment = await db.scalar(
            select(Payment).where(
                Payment.id == payload.payment_id,
                Payment.user_id == user.id,
            )
        )
        if payment is None:
            raise AppException(
                code="PAYMENT_NOT_FOUND",
                message="Payment transaction not found for current user.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        tx_id = f"SANDBOX_{payment.id.hex[:12].upper()}"
        return await cls._finalize_payment(
            db=db,
            idempotency_key=payment.idempotency_key,
            transaction_id=tx_id,
            amount_vnd=payment.amount,
            is_success=payload.outcome == "succeeded",
            raw_payload={
                "sandbox_confirmed": True,
                "outcome": payload.outcome,
                "gateway": payment.gateway,
            },
            ip_address=ip_address,
        )

    @classmethod
    async def handle_vnpay_webhook(
        cls,
        db: AsyncSession,
        params: dict[str, str],
        *,
        ip_address: str | None = None,
    ) -> WebhookAckResponse:
        settings = get_settings()
        secret = settings.vnpay_hash_secret or "dev_vnpay_secret"
        if not verify_vnpay_signature(params, secret):
            raise AppException(
                code="INVALID_PAYMENT_SIGNATURE",
                message="Invalid VNPay HMAC-SHA512 signature.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        txn_ref = params.get("vnp_TxnRef", "")
        tx_id = params.get("vnp_TransactionNo", "") or txn_ref
        amount_vnd = int(params.get("vnp_Amount", "0")) // 100
        is_success = params.get("vnp_ResponseCode") == "00"

        return await cls._finalize_payment(
            db=db,
            idempotency_key=txn_ref,
            transaction_id=tx_id,
            amount_vnd=amount_vnd,
            is_success=is_success,
            raw_payload=dict(params),
            ip_address=ip_address,
        )

    @classmethod
    async def handle_momo_webhook(
        cls,
        db: AsyncSession,
        payload: MomoWebhookPayload,
        *,
        ip_address: str | None = None,
    ) -> WebhookAckResponse:
        settings = get_settings()
        secret = settings.momo_secret_key or "dev_momo_secret"
        raw = payload.model_dump(mode="json")
        if not verify_momo_ipn_signature(
            payload=raw,
            access_key=settings.momo_access_key,
            secret_key=secret,
        ):
            raise AppException(
                code="INVALID_PAYMENT_SIGNATURE",
                message="Invalid MoMo HMAC-SHA256 signature.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        return await cls._finalize_payment(
            db=db,
            idempotency_key=payload.orderId,
            transaction_id=str(payload.transId),
            amount_vnd=payload.amount,
            is_success=payload.resultCode == 0,
            raw_payload=raw,
            ip_address=ip_address,
        )

    @classmethod
    async def _finalize_payment(
        cls,
        *,
        db: AsyncSession,
        idempotency_key: str,
        transaction_id: str,
        amount_vnd: int,
        is_success: bool,
        raw_payload: dict[str, object],
        ip_address: str | None = None,
    ) -> WebhookAckResponse:
        payment = await db.scalar(
            select(Payment).where(Payment.idempotency_key == idempotency_key).with_for_update()
        )
        if payment is None:
            raise AppException(
                code="PAYMENT_NOT_FOUND",
                message="Payment transaction reference not found.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        if payment.status == "succeeded":
            return WebhookAckResponse(received=True, idempotent=True, payment_status="succeeded")

        if amount_vnd != payment.amount:
            raise AppException(
                code="AMOUNT_MISMATCH",
                message="Webhook amount does not match expected order amount.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        now = datetime.now(UTC)
        existing_meta = payment.raw_payload if isinstance(payment.raw_payload, dict) else {}
        duration_days = int(existing_meta.get("duration_days", PREMIUM_DURATION_DAYS))
        billing_tier = str(existing_meta.get("billing_tier", BillingTier.MONTHLY_PREMIUM.value))
        if billing_tier not in (
            BillingTier.JOB_HUNT_PASS.value,
            BillingTier.MONTHLY_PREMIUM.value,
            BillingTier.PROFESSIONAL.value,
        ):
            billing_tier = BillingTier.MONTHLY_PREMIUM.value

        payment.transaction_id = transaction_id
        payment.raw_payload = {
            **existing_meta,
            "webhook": raw_payload,
        }
        payment.updated_at = now

        if not is_success:
            payment.status = "failed"
            await AuditService.log_event(
                db,
                action="payment.failed",
                resource_type="payment",
                user_id=payment.user_id,
                resource_id=payment.id,
                ip_address=ip_address,
                metadata={
                    "gateway": payment.gateway,
                    "billing_tier": billing_tier,
                    "transaction_id": transaction_id,
                },
            )
            await db.commit()
            return WebhookAckResponse(received=True, idempotent=False, payment_status="failed")

        payment.status = "succeeded"
        payment.paid_at = now

        subscription = await db.scalar(
            select(Subscription).where(Subscription.id == payment.subscription_id)
        )
        if subscription is not None:
            subscription.plan = "premium"
            subscription.billing_tier = billing_tier
            subscription.status = "active"
            subscription.ai_quota_limit = None
            subscription.started_at = now
            subscription.expires_at = now + timedelta(days=duration_days)
            subscription.updated_at = now

        await AuditService.log_event(
            db,
            action="payment.succeeded",
            resource_type="payment",
            user_id=payment.user_id,
            resource_id=payment.id,
            ip_address=ip_address,
            metadata={
                "gateway": payment.gateway,
                "billing_tier": billing_tier,
                "duration_days": duration_days,
                "amount": payment.amount,
                "transaction_id": transaction_id,
            },
        )
        await AuditService.log_event(
            db,
            action="subscription.upgraded",
            resource_type="subscription",
            user_id=payment.user_id,
            resource_id=payment.subscription_id,
            ip_address=ip_address,
            metadata={
                "plan": "premium",
                "billing_tier": billing_tier,
                "duration_days": duration_days,
            },
        )
        await db.commit()
        return WebhookAckResponse(received=True, idempotent=False, payment_status="succeeded")
