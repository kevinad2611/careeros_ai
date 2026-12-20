import csv
import io
import re
import secrets
import time
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.core.metrics import PAYMENT_MISMATCH_TOTAL
from app.modules.admin.models import ConfigVersion, FeatureFlag
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.auth.models import User
from app.modules.billing.adapters import (
    GATEWAY_ADAPTERS,
    PayOSGatewayAdapter,
    SePayGatewayAdapter,
    get_gateway_adapter,
)
from app.modules.billing.models import (
    Order,
    PaymentAttempt,
    PaymentWebhookInbox,
    ReconciliationItem,
)
from app.modules.billing.schemas import (
    AdminUpdateGatewayRequest,
    BankTransferInstruction,
    CreateOrderRequest,
    GatewayOptionResponse,
    OrderResponse,
    ReconciliationItemResponse,
    ReconciliationVerifyRequest,
    RefundOrderRequest,
    StatementImportRowResult,
    StatementImportSummaryResponse,
)
from app.modules.catalog.models import PlanVersion
from app.modules.catalog.service import PlanCatalogService
from app.modules.subscription.models import Payment, Subscription


class BillingService:
    """Commercial Order, Vietcombank P0 Bank Transfer & 2-Step Finance Reconciliation Service."""

    @staticmethod
    async def is_gateway_enabled(db: AsyncSession, gateway_code: str) -> bool:
        adapter = get_gateway_adapter(gateway_code)
        if adapter is None:
            return False
        flag = await db.scalar(select(FeatureFlag).where(FeatureFlag.key == adapter.flag_key))
        if flag is None:
            # payOS (primary automated VietQR) & Vietcombank (manual fallback) enabled by default
            return gateway_code in ("payos", "vietcombank")
        return bool(flag.is_enabled)

    @staticmethod
    async def list_gateways(
        db: AsyncSession,
        *,
        only_enabled: bool = True,
        settings: Settings | None = None,
    ) -> list[GatewayOptionResponse]:
        cfg = settings or get_settings()
        primary_override: str | None = None
        try:
            cfg_row = await db.scalar(
                select(ConfigVersion)
                .where(
                    ConfigVersion.config_key == "payment.primary_gateway",
                    ConfigVersion.is_active.is_(True),
                )
                .order_by(ConfigVersion.version.desc())
            )
            if cfg_row is not None and isinstance(cfg_row.value_json, dict):
                raw_primary = cfg_row.value_json.get("gateway_code")
                if isinstance(raw_primary, str) and raw_primary.strip():
                    primary_override = raw_primary.strip().lower()
        except Exception:
            primary_override = None

        items: list[GatewayOptionResponse] = []
        for code, adapter in GATEWAY_ADAPTERS.items():
            enabled = await BillingService.is_gateway_enabled(db, code)
            if only_enabled and not enabled:
                continue
            is_primary = (code == primary_override) if primary_override else adapter.is_primary
            missing = adapter.missing_env_keys(cfg)
            items.append(
                GatewayOptionResponse(
                    gateway_code=code,
                    display_name_vi=adapter.display_name_vi,
                    display_name_en=adapter.display_name_en,
                    enabled=enabled,
                    is_primary=is_primary,
                    is_automated=adapter.is_automated,
                    priority_rank=adapter.priority_rank,
                    bank_config_ready=adapter.is_bank_config_ready(cfg),
                    cost_tier_vi=adapter.cost_tier_vi,
                    cost_tier_en=adapter.cost_tier_en,
                    settlement_speed_vi=adapter.settlement_speed_vi,
                    settlement_speed_en=adapter.settlement_speed_en,
                    webhook_path=adapter.webhook_path,
                    required_env_keys=list(adapter.required_env_keys),
                    missing_env_keys=missing,
                    environment=cfg.app_env,
                    description_vi=adapter.description_vi,
                    description_en=adapter.description_en,
                )
            )
        items.sort(key=lambda g: (0 if g.is_primary else 1, g.priority_rank))
        return items

    @staticmethod
    async def admin_update_gateway(
        db: AsyncSession,
        *,
        actor: AdminContext,
        gateway_code: str,
        req: AdminUpdateGatewayRequest,
        settings: Settings | None = None,
    ) -> GatewayOptionResponse:
        """Toggle payment gateway enabled/disabled and optionally promote to Primary."""
        code = gateway_code.strip().lower()
        adapter = get_gateway_adapter(code)
        if adapter is None:
            raise AppException(
                code="GATEWAY_NOT_SUPPORTED",
                message=f"Unsupported payment gateway '{code}'.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        now = datetime.now(UTC)
        flag = await db.scalar(select(FeatureFlag).where(FeatureFlag.key == adapter.flag_key))
        prev_enabled = (
            bool(flag.is_enabled) if flag is not None else (code in ("payos", "vietcombank"))
        )
        if flag is None:
            flag = FeatureFlag(
                id=uuid.uuid4(),
                key=adapter.flag_key,
                name_vi=adapter.display_name_vi,
                name_en=adapter.display_name_en,
                description=adapter.description_vi,
                is_enabled=req.enabled,
                scope_type="platform",
                version=1,
                previous_state_json={"is_enabled": prev_enabled},
                updated_by=actor.user.id,
                created_at=now,
                updated_at=now,
            )
            db.add(flag)
        else:
            flag.previous_state_json = {"is_enabled": bool(flag.is_enabled)}
            flag.is_enabled = req.enabled
            flag.version = int(flag.version) + 1
            flag.updated_by = actor.user.id
            flag.updated_at = now

        if req.set_as_primary and req.enabled:
            prev_cfgs = list(
                (
                    await db.scalars(
                        select(ConfigVersion).where(
                            ConfigVersion.config_key == "payment.primary_gateway",
                            ConfigVersion.is_active.is_(True),
                        )
                    )
                ).all()
            )
            max_ver = 0
            for pc in prev_cfgs:
                pc.is_active = False
                max_ver = max(max_ver, int(pc.version))
            db.add(
                ConfigVersion(
                    id=uuid.uuid4(),
                    config_key="payment.primary_gateway",
                    category="payment",
                    version=max_ver + 1,
                    value_json={"gateway_code": code},
                    is_active=True,
                    change_reason=req.reason.strip(),
                    created_by=actor.user.id,
                    created_at=now,
                )
            )

        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="billing.gateway.updated",
            resource_type="payment_gateway",
            resource_id=code,
            before={"enabled": prev_enabled},
            after={"enabled": req.enabled, "set_as_primary": req.set_as_primary},
            reason=req.reason.strip(),
        )
        await db.commit()

        all_gws = await BillingService.list_gateways(db, only_enabled=False, settings=settings)
        for item in all_gws:
            if item.gateway_code == code:
                return item
        raise AppException(
            code="GATEWAY_NOT_FOUND",
            message=f"Gateway '{code}' not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    @staticmethod
    def _build_bank_instruction(
        order: Order,
        attempt: PaymentAttempt | None,
    ) -> BankTransferInstruction | None:
        # SECURITY: Strip QR codes, checkout URLs & bank details on non-pending orders.
        if order.status != "pending":
            return None
        if order.gateway_code not in ("payos", "sepay", "vietcombank"):
            return None
        snap = (attempt.bank_snapshot if attempt else {}) or {}
        ready = bool(snap.get("bank_config_ready", False))
        is_payos = order.gateway_code == "payos"
        raw_payos_code = snap.get("payos_order_code")
        payos_code = int(raw_payos_code) if raw_payos_code is not None else None
        return BankTransferInstruction(
            bank_name=str(
                snap.get("bank_name")
                or (
                    "payOS Automated VietQR"
                    if is_payos
                    else "Vietcombank (Ngân hàng TMCP Ngoại thương Việt Nam)"
                )
            ),
            bank_bin=str(snap.get("bank_bin") or ""),
            account_number=str(snap.get("account_number") or ""),
            account_name=str(snap.get("account_name") or ""),
            branch=str(snap.get("branch") or ""),
            amount_vnd=int(order.amount_vnd),
            payment_reference=order.payment_reference,
            qr_image_url=attempt.qr_payload if attempt else None,
            checkout_url=str(snap["checkout_url"]) if snap.get("checkout_url") else None,
            payos_order_code=payos_code,
            bank_config_ready=ready,
            config_warning_vi=(
                None
                if ready
                else (
                    "Thông tin kết nối payOS chưa được cấu hình trong biến môi trường bảo mật "
                    "(PAYOS_CLIENT_ID, PAYOS_API_KEY, PAYOS_CHECKSUM_KEY)."
                    if is_payos
                    else "Thông tin tài khoản Vietcombank chưa được cấu hình trong biến môi trường "
                    "bảo mật (VCB_BANK_BIN, VCB_ACCOUNT_NUMBER, VCB_ACCOUNT_NAME)."
                )
            ),
            config_warning_en=(
                None
                if ready
                else (
                    "payOS secrets (PAYOS_CLIENT_ID, PAYOS_API_KEY, PAYOS_CHECKSUM_KEY) "
                    "are not yet configured in this environment."
                    if is_payos
                    else "Vietcombank beneficiary secrets (VCB_BANK_BIN, VCB_ACCOUNT_NUMBER, "
                    "VCB_ACCOUNT_NAME) are not yet configured in this environment."
                )
            ),
        )

    @staticmethod
    def _map_order(order: Order, attempt: PaymentAttempt | None) -> OrderResponse:
        return OrderResponse(
            id=order.id,
            order_code=order.order_code,
            user_id=order.user_id,
            plan_version_id=order.plan_version_id,
            plan_code=order.plan_code,
            amount_vnd=int(order.amount_vnd),
            currency=order.currency,
            gateway_code=order.gateway_code,
            payment_reference=order.payment_reference,
            status=order.status,
            expires_at=order.expires_at,
            paid_at=order.paid_at,
            created_at=order.created_at,
            bank_instruction=BillingService._build_bank_instruction(order, attempt),
        )

    @staticmethod
    def _extract_payos_remote_id(
        order: Order,
        attempt: PaymentAttempt | None,
    ) -> int | str | None:
        snap = (attempt.bank_snapshot if attempt else {}) or {}
        raw_code = snap.get("payos_order_code")
        if raw_code is not None and str(raw_code).strip():
            return int(raw_code)
        if attempt and attempt.provider_txn_id:
            return attempt.provider_txn_id
        ref = (order.payment_reference or "").strip()
        if ref.upper().startswith("COS") and ref[3:].isdigit():
            return int(ref[3:])
        return None

    @staticmethod
    async def _sync_payos_order_remote_cancel(
        db: AsyncSession,
        *,
        order: Order,
        attempt: PaymentAttempt | None,
        target_local_status: str,
        reason: str,
        settings: Settings | None = None,
    ) -> bool:
        """Safely synchronize local order expiry/cancellation with payOS API v2.

        Security invariant:
        - Always queries payOS GET /v2/payment-requests/{id} first before cancelling.
        - Never cancels an order if payOS reports PAID (prevents race-condition loss).
        - Marks bank_snapshot['payos_remote_synced'] = True once confirmed CANCELLED/EXPIRED.
        """
        cfg = settings or get_settings()
        now = datetime.now(UTC)
        snap = dict((attempt.bank_snapshot if attempt else {}) or {})
        if order.gateway_code != "payos":
            changed = False
            if order.status != target_local_status:
                order.status = target_local_status
                order.updated_at = now
                changed = True
            if attempt is not None and attempt.status == "pending":
                attempt.status = "expired"
                attempt.updated_at = now
                changed = True
            return changed

        if snap.get("payos_remote_synced") is True:
            changed = False
            if order.status != target_local_status:
                order.status = target_local_status
                order.updated_at = now
                changed = True
            return changed

        adapter = get_gateway_adapter("payos")
        remote_id = BillingService._extract_payos_remote_id(order, attempt)
        if (
            not isinstance(adapter, PayOSGatewayAdapter)
            or not adapter.is_bank_config_ready(cfg)
            or remote_id is None
        ):
            order.status = target_local_status
            order.updated_at = now
            if attempt is not None and attempt.status == "pending":
                attempt.status = "expired"
                attempt.updated_at = now
            return True

        remote_info = await adapter.get_payment_link_status_async(
            order_code_or_id=remote_id,
            settings=cfg,
        )
        if remote_info is not None:
            remote_status = remote_info["status"]
            if remote_status == "PAID" and remote_info["amount_paid"] >= int(order.amount_vnd):
                # Do NOT cancel a paid order on payOS; keep awaiting webhook/reconciliation.
                return False
            if remote_status in {"CANCELLED", "EXPIRED"}:
                order.status = target_local_status
                order.updated_at = now
                if attempt is not None:
                    if attempt.status == "pending":
                        attempt.status = "expired"
                    snap["payos_remote_synced"] = True
                    snap["payos_remote_status"] = remote_status
                    snap["payos_synced_at"] = now.isoformat()
                    attempt.bank_snapshot = snap
                    attempt.updated_at = now
                return True

        cancel_res = await adapter.cancel_payment_link_async(
            order_code_or_id=remote_id,
            reason=reason,
            settings=cfg,
        )
        order.status = target_local_status
        order.updated_at = now
        if attempt is not None:
            if attempt.status == "pending":
                attempt.status = "expired"
            if cancel_res.get("ok"):
                snap["payos_remote_synced"] = True
                snap["payos_remote_status"] = str(cancel_res.get("remote_status") or "CANCELLED")
                snap["payos_synced_at"] = now.isoformat()
                attempt.bank_snapshot = snap
            attempt.updated_at = now
        return True

    @staticmethod
    async def create_order(
        db: AsyncSession,
        *,
        user: User,
        req: CreateOrderRequest,
        settings: Settings | None = None,
    ) -> OrderResponse:
        cfg = settings or get_settings()
        gateway_code = req.gateway_code.strip().lower()
        adapter = get_gateway_adapter(gateway_code)
        if adapter is None:
            raise AppException(
                code="GATEWAY_NOT_SUPPORTED",
                message=f"Unsupported payment gateway '{gateway_code}'.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        if not await BillingService.is_gateway_enabled(db, gateway_code):
            raise AppException(
                code="GATEWAY_DISABLED",
                message=(
                    f"Payment gateway '{gateway_code}' is disabled by Control Panel policy "
                    "(CR-CP-002)."
                ),
                status_code=status.HTTP_403_FORBIDDEN,
            )

        # Ensure baseline v1 published plans exist
        await PlanCatalogService.ensure_default_plans_seeded(db)

        plan_version = await db.scalar(
            select(PlanVersion)
            .where(
                PlanVersion.plan_code == req.plan_code,
                PlanVersion.status == "published",
            )
            .order_by(PlanVersion.version_number.desc())
        )
        if plan_version is None:
            raise AppException(
                code="PLAN_NOT_FOUND",
                message=f"No published plan version found for '{req.plan_code}'.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if int(plan_version.price_vnd) <= 0:
            raise AppException(
                code="FREE_PLAN_NO_CHECKOUT",
                message="Free plan does not require a payment order.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        idem_key = (req.idempotency_key or f"ord-{user.id}-{uuid.uuid4().hex}").strip()
        existing_attempt = await db.scalar(
            select(PaymentAttempt).where(PaymentAttempt.idempotency_key == idem_key)
        )
        if existing_attempt is not None:
            existing_order = await db.scalar(
                select(Order).where(
                    Order.id == existing_attempt.order_id,
                    Order.user_id == user.id,
                )
            )
            if existing_order is not None:
                return BillingService._map_order(existing_order, existing_attempt)

        now = datetime.now(UTC)
        short_token = secrets.token_hex(4).upper()
        order_code = f"ORD-{now.strftime('%Y%m%d')}-{short_token}"
        payos_numeric_code = (int(time.time() * 1000) % 8_999_999_999) + 1_000_000_000
        payment_reference = (
            f"COS{payos_numeric_code}" if gateway_code == "payos" else f"COS{short_token}"
        )
        expires_at = now + timedelta(minutes=max(5, int(cfg.vcb_order_expiry_minutes)))

        # Auto-cancel prior pending payOS orders so only 1 active QR exists at a time.
        if gateway_code == "payos":
            prior_pending_orders = (
                await db.scalars(
                    select(Order).where(
                        Order.user_id == user.id,
                        Order.gateway_code == "payos",
                        Order.status == "pending",
                    )
                )
            ).all()
            for prior_order in prior_pending_orders:
                prior_attempt = await db.scalar(
                    select(PaymentAttempt)
                    .where(PaymentAttempt.order_id == prior_order.id)
                    .order_by(PaymentAttempt.created_at.desc())
                )
                await BillingService._sync_payos_order_remote_cancel(
                    db,
                    order=prior_order,
                    attempt=prior_attempt,
                    target_local_status="cancelled",
                    reason=f"Superseded by new order {order_code}",
                    settings=cfg,
                )

        order = Order(
            id=uuid.uuid4(),
            order_code=order_code,
            user_id=user.id,
            plan_version_id=plan_version.id,
            plan_code=plan_version.plan_code,
            amount_vnd=int(plan_version.price_vnd),
            currency=plan_version.currency,
            gateway_code=gateway_code,
            payment_reference=payment_reference,
            status="pending",
            expires_at=expires_at,
            created_at=now,
            updated_at=now,
        )
        db.add(order)
        await db.flush()

        if isinstance(adapter, PayOSGatewayAdapter):
            init_result = await adapter.create_payment_link_async(
                numeric_order_code=payos_numeric_code,
                order_code=order_code,
                amount_vnd=int(order.amount_vnd),
                description=payment_reference,
                expires_at=expires_at,
                settings=cfg,
            )
        else:
            init_result = adapter.create_payment(
                order_code=order_code,
                amount_vnd=int(order.amount_vnd),
                payment_reference=payment_reference,
                settings=cfg,
            )
        attempt = PaymentAttempt(
            id=uuid.uuid4(),
            order_id=order.id,
            gateway_code=gateway_code,
            idempotency_key=idem_key,
            amount_vnd=int(order.amount_vnd),
            status="pending",
            provider_txn_id=init_result.provider_txn_id,
            qr_payload=init_result.qr_payload,
            bank_snapshot=init_result.bank_snapshot,
            created_at=now,
            updated_at=now,
        )
        db.add(attempt)
        await db.flush()

        if gateway_code == "vietcombank":
            rec = ReconciliationItem(
                id=uuid.uuid4(),
                order_id=order.id,
                payment_attempt_id=attempt.id,
                gateway_code=gateway_code,
                expected_amount_vnd=int(order.amount_vnd),
                expected_reference=payment_reference,
                beneficiary_matched=False,
                status="pending",
                created_at=now,
                updated_at=now,
            )
            db.add(rec)

        await db.commit()
        return BillingService._map_order(order, attempt)

    @staticmethod
    async def get_user_order(
        db: AsyncSession,
        *,
        user: User,
        order_id: uuid.UUID,
        settings: Settings | None = None,
    ) -> OrderResponse:
        order = await db.scalar(
            select(Order).where(Order.id == order_id, Order.user_id == user.id)
        )
        if order is None:
            raise AppException(
                code="ORDER_NOT_FOUND",
                message="Order not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        attempt = await db.scalar(
            select(PaymentAttempt)
            .where(PaymentAttempt.order_id == order.id)
            .order_by(PaymentAttempt.created_at.desc())
        )
        now = datetime.now(UTC)
        is_expired_pending = (
            order.status == "pending" and order.expires_at is not None and order.expires_at < now
        )
        snap = (attempt.bank_snapshot if attempt else {}) or {}
        needs_remote_cancel_sync = (
            order.gateway_code == "payos"
            and order.status in {"expired", "cancelled"}
            and not snap.get("payos_remote_synced")
        )
        if is_expired_pending or needs_remote_cancel_sync:
            target_status = "cancelled" if order.status == "cancelled" else "expired"
            changed = await BillingService._sync_payos_order_remote_cancel(
                db,
                order=order,
                attempt=attempt,
                target_local_status=target_status,
                reason="Order expired on CareerOS AI",
                settings=settings,
            )
            if changed:
                await db.commit()

        return BillingService._map_order(order, attempt)

    @staticmethod
    async def cancel_user_order(
        db: AsyncSession,
        *,
        user: User,
        order_id: uuid.UUID,
        settings: Settings | None = None,
    ) -> OrderResponse:
        """Allow the authenticated order owner to cancel their pending order on CareerOS & payOS."""
        order = await db.scalar(
            select(Order).where(Order.id == order_id, Order.user_id == user.id)
        )
        if order is None:
            raise AppException(
                code="ORDER_NOT_FOUND",
                message="Order not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if order.status in {"paid", "refunded"}:
            raise AppException(
                code="ORDER_ALREADY_FINAL",
                message=f"Cannot cancel order in '{order.status}' status.",
                status_code=status.HTTP_409_CONFLICT,
            )
        attempt = await db.scalar(
            select(PaymentAttempt)
            .where(PaymentAttempt.order_id == order.id)
            .order_by(PaymentAttempt.created_at.desc())
        )
        changed = await BillingService._sync_payos_order_remote_cancel(
            db,
            order=order,
            attempt=attempt,
            target_local_status="cancelled",
            reason="Cancelled by user on CareerOS AI",
            settings=settings,
        )
        if changed:
            await db.commit()
        return BillingService._map_order(order, attempt)

    @staticmethod
    async def list_user_orders(
        db: AsyncSession,
        *,
        user: User,
        settings: Settings | None = None,
    ) -> list[OrderResponse]:
        orders = (
            await db.scalars(
                select(Order)
                .where(Order.user_id == user.id)
                .order_by(Order.created_at.desc())
                .limit(50)
            )
        ).all()
        now = datetime.now(UTC)
        mutated = False
        remote_sync_budget = 6
        results: list[OrderResponse] = []
        for order in orders:
            attempt = await db.scalar(
                select(PaymentAttempt)
                .where(PaymentAttempt.order_id == order.id)
                .order_by(PaymentAttempt.created_at.desc())
            )
            is_expired_pending = (
                order.status == "pending"
                and order.expires_at is not None
                and order.expires_at < now
            )
            snap = (attempt.bank_snapshot if attempt else {}) or {}
            needs_remote_cancel_sync = (
                order.gateway_code == "payos"
                and order.status in {"expired", "cancelled"}
                and not snap.get("payos_remote_synced")
            )
            if (is_expired_pending or needs_remote_cancel_sync) and remote_sync_budget > 0:
                if order.gateway_code == "payos":
                    remote_sync_budget -= 1
                target_status = "cancelled" if order.status == "cancelled" else "expired"
                changed = await BillingService._sync_payos_order_remote_cancel(
                    db,
                    order=order,
                    attempt=attempt,
                    target_local_status=target_status,
                    reason="Order expired on CareerOS AI",
                    settings=settings,
                )
                if changed:
                    mutated = True
            elif is_expired_pending:
                order.status = "expired"
                order.updated_at = now
                mutated = True
            results.append(BillingService._map_order(order, attempt))
        if mutated:
            await db.commit()
        return results

    @staticmethod
    async def _map_reconciliation(
        db: AsyncSession,
        item: ReconciliationItem,
    ) -> ReconciliationItemResponse:
        order = await db.scalar(select(Order).where(Order.id == item.order_id))
        user_email: str | None = None
        if order is not None:
            user_email = await db.scalar(select(User.email).where(User.id == order.user_id))
        return ReconciliationItemResponse(
            id=item.id,
            order_id=item.order_id,
            order_code=order.order_code if order else "",
            plan_code=order.plan_code if order else "",
            order_status=order.status if order else "unknown",
            user_email=user_email,
            payment_attempt_id=item.payment_attempt_id,
            gateway_code=item.gateway_code,
            bank_txn_id=item.bank_txn_id,
            expected_amount_vnd=int(item.expected_amount_vnd),
            received_amount_vnd=item.received_amount_vnd,
            expected_reference=item.expected_reference,
            received_reference=item.received_reference,
            beneficiary_matched=bool(item.beneficiary_matched),
            mismatch_reason=item.mismatch_reason,
            status=item.status,
            submitted_by=item.submitted_by,
            resolved_by=item.resolved_by,
            resolution_note=item.resolution_note,
            resolved_at=item.resolved_at,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )

    @staticmethod
    async def list_reconciliations(
        db: AsyncSession,
        *,
        status_filter: str | None = None,
    ) -> list[ReconciliationItemResponse]:
        stmt = select(ReconciliationItem).order_by(ReconciliationItem.created_at.desc()).limit(100)
        if status_filter:
            stmt = stmt.where(ReconciliationItem.status == status_filter)
        rows = (await db.scalars(stmt)).all()
        return [await BillingService._map_reconciliation(db, row) for row in rows]

    @staticmethod
    async def verify_reconciliation(
        db: AsyncSession,
        *,
        actor: AdminContext,
        item_id: uuid.UUID,
        req: ReconciliationVerifyRequest,
    ) -> ReconciliationItemResponse:
        """Step 1 of 2-step Finance Verification: match bank statement vs Order."""
        item = await db.scalar(select(ReconciliationItem).where(ReconciliationItem.id == item_id))
        if item is None:
            raise AppException(
                code="RECONCILIATION_NOT_FOUND",
                message="Reconciliation item not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if item.status in {"approved", "refunded"}:
            raise AppException(
                code="RECONCILIATION_ALREADY_FINAL",
                message=f"Reconciliation item is already '{item.status}'.",
                status_code=status.HTTP_409_CONFLICT,
            )

        dup = await db.scalar(
            select(ReconciliationItem).where(
                ReconciliationItem.bank_txn_id == req.bank_txn_id.strip(),
                ReconciliationItem.id != item.id,
            )
        )
        if dup is not None:
            raise AppException(
                code="DUPLICATE_BANK_TXN",
                message="This bank transaction ID was already used on another reconciliation item.",
                status_code=status.HTTP_409_CONFLICT,
            )

        adapter = get_gateway_adapter(item.gateway_code)
        assert adapter is not None
        ok, mismatch_reason = adapter.reconcile(
            expected_amount_vnd=int(item.expected_amount_vnd),
            received_amount_vnd=int(req.received_amount_vnd),
            expected_reference=item.expected_reference,
            received_reference=req.received_reference,
            beneficiary_matched=req.beneficiary_matched,
        )

        now = datetime.now(UTC)
        before_status = item.status
        item.bank_txn_id = req.bank_txn_id.strip()
        item.received_amount_vnd = int(req.received_amount_vnd)
        item.received_reference = req.received_reference.strip()
        item.beneficiary_matched = bool(req.beneficiary_matched)
        item.submitted_by = actor.user.id
        item.resolution_note = req.note
        item.updated_at = now

        if ok:
            item.status = "matched"
            item.mismatch_reason = None
        else:
            item.status = "mismatch"
            item.mismatch_reason = mismatch_reason
            PAYMENT_MISMATCH_TOTAL.labels(gateway=item.gateway_code).inc()

        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="billing.reconciliation.verified",
            resource_type="reconciliation_item",
            resource_id=str(item.id),
            before={"status": before_status},
            after={
                "status": item.status,
                "bank_txn_id": item.bank_txn_id,
                "received_amount_vnd": item.received_amount_vnd,
                "mismatch_reason": item.mismatch_reason,
            },
            reason=req.note,
        )
        await db.commit()
        return await BillingService._map_reconciliation(db, item)

    @staticmethod
    async def approve_reconciliation(
        db: AsyncSession,
        *,
        actor: AdminContext,
        item_id: uuid.UUID,
        note: str | None = None,
    ) -> ReconciliationItemResponse:
        """Step 2 of 2-step Finance Verification: idempotently activate subscription."""
        if "payments:reconcile" not in actor.permissions:
            raise AppException(
                code="ADMIN_FORBIDDEN",
                message="Finance reconciliation permission ('payments:reconcile') is required.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        item = await db.scalar(
            select(ReconciliationItem).where(ReconciliationItem.id == item_id).with_for_update()
        )
        if item is None:
            raise AppException(
                code="RECONCILIATION_NOT_FOUND",
                message="Reconciliation item not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        order = await db.scalar(
            select(Order).where(Order.id == item.order_id).with_for_update()
        )
        if order is None:
            raise AppException(
                code="ORDER_NOT_FOUND",
                message="Associated order not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        # CR-CP-002 (b): Idempotent guard — approving an already-paid order NEVER grants twice
        if order.status == "paid" and item.status == "approved":
            return await BillingService._map_reconciliation(db, item)

        if item.status != "matched":
            raise AppException(
                code="RECONCILIATION_NOT_MATCHED",
                message=(
                    f"Cannot approve reconciliation in status '{item.status}'. "
                    "Bank transfer must pass amount, reference & beneficiary matching first."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )

        # SEC-02 / P10-GAP-06: Strict Maker-Checker (4-eyes) — verifier cannot self-approve
        if item.submitted_by is not None and item.submitted_by == actor.user.id:
            await record_admin_audit(
                db,
                actor=actor.user,
                actor_roles=sorted(actor.roles),
                action="billing.reconciliation.self_approval_blocked",
                resource_type="reconciliation_item",
                resource_id=str(item.id),
                before={"status": item.status, "order_status": order.status},
                after={"blocked": True},
                reason="Maker-checker violation: verifier attempted self-approval",
            )
            await db.commit()
            raise AppException(
                code="SELF_APPROVAL_FORBIDDEN",
                message=(
                    "Maker-checker policy: the finance operator who verified the bank "
                    "statement cannot approve and activate the same order."
                ),
                status_code=status.HTTP_403_FORBIDDEN,
            )

        plan_version = await db.scalar(
            select(PlanVersion).where(PlanVersion.id == order.plan_version_id)
        )
        if plan_version is None:
            raise AppException(
                code="PLAN_VERSION_NOT_FOUND",
                message="Plan version snapshot missing.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        now = datetime.now(UTC)
        order.status = "paid"
        order.paid_at = now
        order.updated_at = now

        if item.payment_attempt_id is not None:
            attempt = await db.scalar(
                select(PaymentAttempt).where(PaymentAttempt.id == item.payment_attempt_id)
            )
            if attempt is not None:
                attempt.status = "succeeded"
                attempt.provider_txn_id = item.bank_txn_id
                attempt.updated_at = now

        item.status = "approved"
        item.resolved_by = actor.user.id
        item.resolved_at = now
        if note:
            item.resolution_note = note
        item.updated_at = now

        # Activate/extend Subscription strictly once
        sub = await db.scalar(
            select(Subscription).where(Subscription.user_id == order.user_id).with_for_update()
        )
        duration_days = max(1, int(plan_version.duration_days or 30))
        if sub is None:
            sub = Subscription(
                id=uuid.uuid4(),
                user_id=order.user_id,
                plan="premium",
                billing_tier=plan_version.plan_code,
                status="active",
                ai_quota_limit=plan_version.ai_quota_limit,
                started_at=now,
                expires_at=now + timedelta(days=duration_days),
                created_at=now,
                updated_at=now,
            )
            db.add(sub)
            await db.flush()
        else:
            base_expiry = (
                sub.expires_at
                if (sub.expires_at is not None and sub.expires_at > now)
                else now
            )
            sub.plan = "premium"
            sub.billing_tier = plan_version.plan_code
            sub.status = "active"
            sub.ai_quota_limit = plan_version.ai_quota_limit
            sub.expires_at = base_expiry + timedelta(days=duration_days)
            sub.updated_at = now

        # Record mirrored historical Payment row for unified Admin KPIs & user billing history
        legacy_idem = f"vcb-order-{order.id}"
        existing_payment = await db.scalar(
            select(Payment).where(Payment.idempotency_key == legacy_idem)
        )
        if existing_payment is None:
            db.add(
                Payment(
                    id=uuid.uuid4(),
                    user_id=order.user_id,
                    subscription_id=sub.id,
                    gateway=order.gateway_code,
                    transaction_id=item.bank_txn_id or order.order_code,
                    idempotency_key=legacy_idem,
                    amount=int(order.amount_vnd),
                    currency=order.currency[:3],
                    status="succeeded",
                    paid_at=now,
                    raw_payload={
                        "order_id": str(order.id),
                        "order_code": order.order_code,
                        "payment_reference": order.payment_reference,
                        "plan_code": order.plan_code,
                        "bank_txn_id": item.bank_txn_id,
                    },
                    created_at=now,
                    updated_at=now,
                )
            )

        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="billing.reconciliation.approved",
            resource_type="order",
            resource_id=str(order.id),
            before={"order_status": "pending", "reconciliation_status": "matched"},
            after={
                "order_status": "paid",
                "reconciliation_status": "approved",
                "plan_code": order.plan_code,
                "amount_vnd": int(order.amount_vnd),
                "bank_txn_id": item.bank_txn_id,
            },
            reason=note,
        )
        await db.commit()
        return await BillingService._map_reconciliation(db, item)

    @staticmethod
    async def reject_reconciliation(
        db: AsyncSession,
        *,
        actor: AdminContext,
        item_id: uuid.UUID,
        note: str | None = None,
    ) -> ReconciliationItemResponse:
        item = await db.scalar(select(ReconciliationItem).where(ReconciliationItem.id == item_id))
        if item is None:
            raise AppException(
                code="RECONCILIATION_NOT_FOUND",
                message="Reconciliation item not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if item.status == "approved":
            raise AppException(
                code="RECONCILIATION_ALREADY_APPROVED",
                message="Cannot reject an already approved reconciliation; use refund instead.",
                status_code=status.HTTP_409_CONFLICT,
            )

        now = datetime.now(UTC)
        before_status = item.status
        item.status = "rejected"
        item.resolved_by = actor.user.id
        item.resolved_at = now
        if note:
            item.resolution_note = note
        item.updated_at = now

        order = await db.scalar(select(Order).where(Order.id == item.order_id))
        if order is not None and order.status == "pending":
            order.status = "disputed"
            order.updated_at = now

        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="billing.reconciliation.rejected",
            resource_type="reconciliation_item",
            resource_id=str(item.id),
            before={"status": before_status},
            after={"status": "rejected"},
            reason=note,
        )
        await db.commit()
        return await BillingService._map_reconciliation(db, item)

    @staticmethod
    async def refund_order(
        db: AsyncSession,
        *,
        actor: AdminContext,
        order_id: uuid.UUID,
        req: RefundOrderRequest,
    ) -> OrderResponse:
        order = await db.scalar(select(Order).where(Order.id == order_id).with_for_update())
        if order is None:
            raise AppException(
                code="ORDER_NOT_FOUND",
                message="Order not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if order.status != "paid":
            raise AppException(
                code="ORDER_NOT_REFUNDABLE",
                message=f"Only paid orders can be refunded (current status: '{order.status}').",
                status_code=status.HTTP_409_CONFLICT,
            )

        now = datetime.now(UTC)
        order.status = "refunded"
        order.updated_at = now

        attempt = await db.scalar(
            select(PaymentAttempt)
            .where(PaymentAttempt.order_id == order.id)
            .order_by(PaymentAttempt.created_at.desc())
        )
        if attempt is not None:
            attempt.status = "refunded"
            attempt.updated_at = now

        rec = await db.scalar(
            select(ReconciliationItem).where(ReconciliationItem.order_id == order.id)
        )
        if rec is not None:
            rec.status = "refunded"
            rec.resolved_by = actor.user.id
            rec.resolved_at = now
            rec.resolution_note = req.reason
            rec.updated_at = now

        legacy_payment = await db.scalar(
            select(Payment).where(Payment.idempotency_key == f"vcb-order-{order.id}")
        )
        if legacy_payment is not None:
            legacy_payment.status = "refunded"
            legacy_payment.updated_at = now

        sub = await db.scalar(
            select(Subscription).where(Subscription.user_id == order.user_id).with_for_update()
        )
        if sub is not None and sub.billing_tier == order.plan_code:
            sub.plan = "free"
            sub.billing_tier = "free"
            sub.ai_quota_limit = 5
            sub.expires_at = None
            sub.updated_at = now

        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="billing.order.refunded",
            resource_type="order",
            resource_id=str(order.id),
            before={"status": "paid"},
            after={"status": "refunded", "amount_vnd": int(order.amount_vnd)},
            reason=req.reason,
        )
        await db.commit()
        return BillingService._map_order(order, attempt)

    @staticmethod
    async def import_bank_statement_csv(
        db: AsyncSession,
        *,
        actor: AdminContext,
        filename: str,
        raw_bytes: bytes,
    ) -> StatementImportSummaryResponse:
        """Import approved Vietcombank CSV statement for Step-1 automated matching (C2).

        Never auto-activates subscriptions — matched rows require Step-2 Maker-Checker approval.
        """
        if not raw_bytes or len(raw_bytes) > 5 * 1024 * 1024:
            raise AppException(
                code="INVALID_STATEMENT_FILE",
                message="Statement CSV must be non-empty and <= 5MB.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        try:
            decoded = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise AppException(
                code="INVALID_STATEMENT_ENCODING",
                message="Statement CSV must be UTF-8 encoded.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            ) from exc

        reader = csv.DictReader(io.StringIO(decoded))
        if not reader.fieldnames:
            raise AppException(
                code="INVALID_STATEMENT_HEADERS",
                message="Statement CSV is missing a header row.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        ref_pattern = re.compile(r"\bCOS[A-Z0-9]{6,16}\b", re.IGNORECASE)
        adapter = get_gateway_adapter("vietcombank")
        assert adapter is not None

        now = datetime.now(UTC)
        results: list[StatementImportRowResult] = []
        matched_count = 0
        mismatch_count = 0
        duplicate_count = 0
        unmatched_count = 0
        invalid_count = 0
        seen_batch_txns: set[str] = set()

        for idx, raw_row in enumerate(reader, start=2):
            norm_row = {
                (k or "").strip().lower(): (v or "").strip() for k, v in raw_row.items() if k
            }
            bank_txn_id = (
                norm_row.get("bank_txn_id")
                or norm_row.get("ma_giao_dich")
                or norm_row.get("transaction_id")
                or norm_row.get("so_ct")
                or ""
            ).strip()
            raw_amount = (
                norm_row.get("amount_vnd")
                or norm_row.get("so_tien")
                or norm_row.get("credit")
                or norm_row.get("amount")
                or ""
            ).strip()
            description = (
                norm_row.get("description")
                or norm_row.get("noi_dung")
                or norm_row.get("reference")
                or ""
            ).strip()
            beneficiary_raw = (norm_row.get("beneficiary_matched") or "true").strip().lower()
            beneficiary_ok = beneficiary_raw not in {"false", "0", "no"}

            digits_only = re.sub(r"[^0-9]", "", raw_amount)
            amount_vnd = int(digits_only) if digits_only else 0

            if not bank_txn_id or amount_vnd <= 0 or not description:
                invalid_count += 1
                results.append(
                    StatementImportRowResult(
                        row_number=idx,
                        bank_txn_id=bank_txn_id,
                        amount_vnd=amount_vnd,
                        description=description,
                        outcome="invalid_skipped",
                        reason="Missing bank_txn_id, positive amount_vnd, or description",
                    )
                )
                continue

            # Duplicate transaction check (within batch or already stored in DB)
            if bank_txn_id in seen_batch_txns:
                duplicate_count += 1
                results.append(
                    StatementImportRowResult(
                        row_number=idx,
                        bank_txn_id=bank_txn_id,
                        amount_vnd=amount_vnd,
                        description=description,
                        outcome="duplicate_skipped",
                        reason="Duplicate bank_txn_id within statement file",
                    )
                )
                continue
            seen_batch_txns.add(bank_txn_id)

            existing_txn = await db.scalar(
                select(ReconciliationItem).where(ReconciliationItem.bank_txn_id == bank_txn_id)
            )
            if existing_txn is not None:
                duplicate_count += 1
                results.append(
                    StatementImportRowResult(
                        row_number=idx,
                        bank_txn_id=bank_txn_id,
                        amount_vnd=amount_vnd,
                        description=description,
                        outcome="duplicate_skipped",
                        reason="bank_txn_id already recorded in reconciliation_items",
                    )
                )
                continue

            ref_match = ref_pattern.search(description.upper())
            if not ref_match:
                unmatched_count += 1
                results.append(
                    StatementImportRowResult(
                        row_number=idx,
                        bank_txn_id=bank_txn_id,
                        amount_vnd=amount_vnd,
                        description=description,
                        outcome="unmatched",
                        reason="No COS payment reference found in transfer description",
                    )
                )
                continue

            extracted_ref = ref_match.group(0).upper()
            item = await db.scalar(
                select(ReconciliationItem).where(
                    ReconciliationItem.expected_reference == extracted_ref,
                    ReconciliationItem.status.in_(("pending", "mismatch")),
                )
            )
            if item is None:
                unmatched_count += 1
                results.append(
                    StatementImportRowResult(
                        row_number=idx,
                        bank_txn_id=bank_txn_id,
                        amount_vnd=amount_vnd,
                        description=description,
                        outcome="unmatched",
                        reason=f"No open reconciliation item for reference '{extracted_ref}'",
                    )
                )
                continue

            order = await db.scalar(select(Order).where(Order.id == item.order_id))
            order_code = order.order_code if order else None

            # Late payment after order expiry -> route to mismatch queue for manual review
            is_expired = order is not None and (
                order.status == "expired"
                or (order.expires_at is not None and order.expires_at < now)
            )

            ok, mismatch_reason = adapter.reconcile(
                expected_amount_vnd=int(item.expected_amount_vnd),
                received_amount_vnd=amount_vnd,
                expected_reference=item.expected_reference,
                received_reference=description,
                beneficiary_matched=beneficiary_ok,
            )
            if is_expired:
                ok = False
                late_msg = (
                    "Late payment received after order expiry — requires manual finance review"
                )
                mismatch_reason = f"{mismatch_reason}; {late_msg}" if mismatch_reason else late_msg

            item.bank_txn_id = bank_txn_id
            item.received_amount_vnd = amount_vnd
            item.received_reference = description[:128]
            item.beneficiary_matched = beneficiary_ok
            item.submitted_by = actor.user.id
            item.updated_at = now

            if ok:
                item.status = "matched"
                item.mismatch_reason = None
                matched_count += 1
                outcome: str = "matched"
            else:
                item.status = "mismatch"
                item.mismatch_reason = mismatch_reason
                PAYMENT_MISMATCH_TOTAL.labels(gateway=item.gateway_code).inc()
                mismatch_count += 1
                outcome = "mismatch"

            results.append(
                StatementImportRowResult(
                    row_number=idx,
                    bank_txn_id=bank_txn_id,
                    amount_vnd=amount_vnd,
                    description=description,
                    outcome=outcome,  # type: ignore[arg-type]
                    order_code=order_code,
                    reason=mismatch_reason,
                )
            )

        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="billing.reconciliation.statement_imported",
            resource_type="reconciliation_batch",
            resource_id=filename[:128],
            after={
                "filename": filename,
                "total_rows": len(results),
                "matched_count": matched_count,
                "mismatch_count": mismatch_count,
                "duplicate_count": duplicate_count,
                "unmatched_count": unmatched_count,
                "invalid_count": invalid_count,
            },
        )
        await db.commit()
        return StatementImportSummaryResponse(
            filename=filename,
            total_rows=len(results),
            matched_count=matched_count,
            mismatch_count=mismatch_count,
            duplicate_count=duplicate_count,
            unmatched_count=unmatched_count,
            invalid_count=invalid_count,
            rows=results,
        )

    @staticmethod
    async def handle_payos_webhook(
        db: AsyncSession,
        *,
        payload: dict[str, Any],
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        """Process real-time payOS webhook with HMAC-SHA256 verification & idempotency."""
        cfg = settings or get_settings()
        adapter = PayOSGatewayAdapter()
        now = datetime.now(UTC)
        data = payload.get("data") or {}
        signature = str(payload.get("signature") or "")

        # payOS webhook URL verification ping (orderCode=123 or test description)
        raw_order_code = data.get("orderCode") if isinstance(data, dict) else None
        if raw_order_code == 123 or (
            isinstance(data, dict) and data.get("description") == "Ma giao dich thu nghiem"
        ):
            return {"status": "webhook_verified", "test_ping": True}

        sig_valid = adapter.verify_webhook(payload=payload, signature=signature, settings=cfg)
        if not sig_valid:
            bad_event_id = f"payos-bad-{uuid.uuid4().hex[:16]}"
            db.add(
                PaymentWebhookInbox(
                    id=uuid.uuid4(),
                    gateway_code="payos",
                    event_id=bad_event_id,
                    signature_valid=False,
                    payload_json=payload,
                    processing_status="failed",
                    error_message="Invalid payOS HMAC-SHA256 signature",
                    received_at=now,
                    created_at=now,
                )
            )
            await db.commit()
            raise AppException(
                code="PAYOS_INVALID_SIGNATURE",
                message="Invalid payOS webhook signature.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        provider_ref = str(data.get("reference") or raw_order_code or uuid.uuid4().hex)
        event_id = f"payos:{provider_ref}"
        existing_inbox = await db.scalar(
            select(PaymentWebhookInbox).where(PaymentWebhookInbox.event_id == event_id)
        )
        if existing_inbox is not None and existing_inbox.processing_status == "processed":
            return {"status": "already_processed", "event_id": event_id}

        inbox = existing_inbox or PaymentWebhookInbox(
            id=uuid.uuid4(),
            gateway_code="payos",
            event_id=event_id,
            signature_valid=True,
            payload_json=payload,
            processing_status="received",
            received_at=now,
            created_at=now,
        )
        if existing_inbox is None:
            db.add(inbox)
            await db.flush()

        # Check payOS payment success flag
        if str(payload.get("code") or "") != "00" or not bool(payload.get("success")):
            inbox.processing_status = "ignored"
            inbox.error_message = f"Non-success payOS code: {payload.get('code')}"
            inbox.processed_at = now
            await db.commit()
            return {"status": "ignored", "event_id": event_id}

        expected_ref = f"COS{raw_order_code}" if raw_order_code is not None else ""
        order = await db.scalar(
            select(Order)
            .where(Order.payment_reference == expected_ref, Order.gateway_code == "payos")
            .with_for_update()
        )
        if order is None:
            inbox.processing_status = "ignored"
            inbox.error_message = f"Order not found for payOS orderCode={raw_order_code}"
            inbox.processed_at = now
            await db.commit()
            return {"status": "order_not_found", "event_id": event_id}

        if order.status == "paid":
            inbox.processing_status = "processed"
            inbox.processed_at = now
            await db.commit()
            return {"status": "already_paid", "order_code": order.order_code}

        received_amount = int(data.get("amount") or 0)
        if received_amount != int(order.amount_vnd):
            PAYMENT_MISMATCH_TOTAL.labels(gateway="payos").inc()
            mismatch_reason = (
                f"payOS amount mismatch: expected {order.amount_vnd}, received {received_amount}"
            )
            db.add(
                ReconciliationItem(
                    id=uuid.uuid4(),
                    order_id=order.id,
                    gateway_code="payos",
                    bank_txn_id=provider_ref[:128],
                    expected_amount_vnd=int(order.amount_vnd),
                    received_amount_vnd=received_amount,
                    expected_reference=order.payment_reference,
                    received_reference=str(data.get("description") or "")[:128],
                    beneficiary_matched=True,
                    mismatch_reason=mismatch_reason,
                    status="mismatch",
                    created_at=now,
                    updated_at=now,
                )
            )
            inbox.processing_status = "failed"
            inbox.error_message = mismatch_reason
            inbox.processed_at = now
            await db.commit()
            return {"status": "amount_mismatch", "order_code": order.order_code}

        plan_version = await db.scalar(
            select(PlanVersion).where(PlanVersion.id == order.plan_version_id)
        )
        duration_days = max(1, int(plan_version.duration_days or 30)) if plan_version else 30
        quota_limit = plan_version.ai_quota_limit if plan_version else None

        order.status = "paid"
        order.paid_at = now
        order.updated_at = now

        attempt = await db.scalar(
            select(PaymentAttempt)
            .where(PaymentAttempt.order_id == order.id)
            .order_by(PaymentAttempt.created_at.desc())
        )
        if attempt is not None:
            attempt.status = "succeeded"
            attempt.provider_txn_id = provider_ref[:128]
            attempt.updated_at = now

        sub = await db.scalar(
            select(Subscription).where(Subscription.user_id == order.user_id).with_for_update()
        )
        if sub is None:
            sub = Subscription(
                id=uuid.uuid4(),
                user_id=order.user_id,
                plan="premium",
                billing_tier=order.plan_code,
                status="active",
                ai_quota_limit=quota_limit,
                started_at=now,
                expires_at=now + timedelta(days=duration_days),
                created_at=now,
                updated_at=now,
            )
            db.add(sub)
            await db.flush()
        else:
            base_exp = sub.expires_at if (sub.expires_at and sub.expires_at > now) else now
            sub.plan = "premium"
            sub.billing_tier = order.plan_code
            sub.status = "active"
            sub.ai_quota_limit = quota_limit
            sub.expires_at = base_exp + timedelta(days=duration_days)
            sub.updated_at = now

        db.add(
            Payment(
                id=uuid.uuid4(),
                user_id=order.user_id,
                subscription_id=sub.id,
                gateway="payos",
                transaction_id=provider_ref[:128],
                idempotency_key=f"payos-wh-{event_id}",
                amount=int(order.amount_vnd),
                currency=order.currency,
                status="succeeded",
                created_at=now,
                updated_at=now,
            )
        )

        inbox.processing_status = "processed"
        inbox.processed_at = now
        await db.commit()
        return {
            "status": "paid",
            "order_code": order.order_code,
            "plan_code": order.plan_code,
            "event_id": event_id,
        }

    @staticmethod
    async def handle_sepay_webhook(
        db: AsyncSession,
        *,
        payload: dict[str, Any],
        auth_header: str,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        """Process real-time SePay webhook (Apikey auth, idempotent inbox, amount check)."""
        cfg = settings or get_settings()
        adapter = SePayGatewayAdapter()
        now = datetime.now(UTC)

        if not adapter.verify_webhook(payload=payload, signature=auth_header, settings=cfg):
            db.add(
                PaymentWebhookInbox(
                    id=uuid.uuid4(),
                    gateway_code="sepay",
                    event_id=f"sepay-bad-{uuid.uuid4().hex[:16]}",
                    signature_valid=False,
                    payload_json=payload,
                    processing_status="failed",
                    error_message="Invalid SePay Apikey authorization header",
                    received_at=now,
                    created_at=now,
                )
            )
            await db.commit()
            raise AppException(
                code="SEPAY_INVALID_API_KEY",
                message="Invalid SePay webhook API key.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        if str(payload.get("transferType") or "").lower() != "in":
            return {"status": "ignored_outgoing"}

        provider_txn_id = str(payload.get("id") or payload.get("referenceCode") or uuid.uuid4().hex)
        event_id = f"sepay:{provider_txn_id}"
        existing_inbox = await db.scalar(
            select(PaymentWebhookInbox).where(PaymentWebhookInbox.event_id == event_id)
        )
        if existing_inbox is not None and existing_inbox.processing_status == "processed":
            return {"status": "already_processed", "event_id": event_id}

        inbox = existing_inbox or PaymentWebhookInbox(
            id=uuid.uuid4(),
            gateway_code="sepay",
            event_id=event_id,
            signature_valid=True,
            payload_json=payload,
            processing_status="received",
            received_at=now,
            created_at=now,
        )
        if existing_inbox is None:
            db.add(inbox)
            await db.flush()

        content = str(payload.get("content") or payload.get("description") or "")
        ref_match = re.search(r"\b(COS[A-Z0-9]{6,16})\b", content.upper())
        if not ref_match:
            inbox.processing_status = "ignored"
            inbox.error_message = "No COS payment reference found in transfer content"
            inbox.processed_at = now
            await db.commit()
            return {"status": "no_reference", "event_id": event_id}

        expected_ref = ref_match.group(1)
        order = await db.scalar(
            select(Order)
            .where(Order.payment_reference == expected_ref, Order.gateway_code == "sepay")
            .with_for_update()
        )
        if order is None:
            inbox.processing_status = "ignored"
            inbox.error_message = f"Order not found for SePay ref={expected_ref}"
            inbox.processed_at = now
            await db.commit()
            return {"status": "order_not_found", "event_id": event_id}

        if order.status == "paid":
            inbox.processing_status = "processed"
            inbox.processed_at = now
            await db.commit()
            return {"status": "already_paid", "order_code": order.order_code}

        received_amount = int(payload.get("transferAmount") or 0)
        if received_amount != int(order.amount_vnd):
            PAYMENT_MISMATCH_TOTAL.labels(gateway="sepay").inc()
            inbox.processing_status = "failed"
            inbox.error_message = (
                f"SePay amount mismatch: expected {order.amount_vnd}, received {received_amount}"
            )
            inbox.processed_at = now
            await db.commit()
            return {"status": "amount_mismatch", "order_code": order.order_code}

        plan_version = await db.scalar(
            select(PlanVersion).where(PlanVersion.id == order.plan_version_id)
        )
        duration_days = max(1, int(plan_version.duration_days or 30)) if plan_version else 30
        quota_limit = plan_version.ai_quota_limit if plan_version else None

        order.status = "paid"
        order.paid_at = now
        order.updated_at = now

        sub = await db.scalar(
            select(Subscription).where(Subscription.user_id == order.user_id).with_for_update()
        )
        if sub is None:
            sub = Subscription(
                id=uuid.uuid4(),
                user_id=order.user_id,
                plan="premium",
                billing_tier=order.plan_code,
                status="active",
                ai_quota_limit=quota_limit,
                started_at=now,
                expires_at=now + timedelta(days=duration_days),
                created_at=now,
                updated_at=now,
            )
            db.add(sub)
            await db.flush()
        else:
            base_exp = sub.expires_at if (sub.expires_at and sub.expires_at > now) else now
            sub.plan = "premium"
            sub.billing_tier = order.plan_code
            sub.status = "active"
            sub.ai_quota_limit = quota_limit
            sub.expires_at = base_exp + timedelta(days=duration_days)
            sub.updated_at = now

        db.add(
            Payment(
                id=uuid.uuid4(),
                user_id=order.user_id,
                subscription_id=sub.id,
                gateway="sepay",
                transaction_id=provider_txn_id[:128],
                idempotency_key=f"sepay-wh-{event_id}",
                amount=int(order.amount_vnd),
                currency=order.currency,
                status="succeeded",
                created_at=now,
                updated_at=now,
            )
        )
        inbox.processing_status = "processed"
        inbox.processed_at = now
        await db.commit()
        return {"status": "paid", "order_code": order.order_code, "event_id": event_id}
