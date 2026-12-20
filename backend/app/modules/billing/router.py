import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Query, Request, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.core.rate_limit import RateLimiter
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.auth.service import AuthService
from app.modules.billing.schemas import (
    AdminUpdateGatewayRequest,
    CreateOrderRequest,
    ReconciliationDecisionRequest,
    ReconciliationVerifyRequest,
    RefundOrderRequest,
)
from app.modules.billing.service import BillingService

router = APIRouter(tags=["Billing & Vietcombank Reconciliation"])


@router.get("/billing/gateways")
async def list_public_payment_gateways(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """List currently enabled payment gateways (CR-CP-002: Vietcombank P0 enabled by default)."""
    items = await BillingService.list_gateways(db, only_enabled=True)
    return build_success_envelope(
        data=[i.model_dump(mode="json") for i in items],
        request_id=request.state.request_id,
    )


_billing_order_limiter = RateLimiter()


@router.post("/billing/orders")
async def create_billing_order(
    request: Request,
    payload: CreateOrderRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    settings = get_settings()
    await _billing_order_limiter.check_limit(
        key=f"billing_orders:{current_user.user_id}",
        max_requests=settings.rate_limit_billing_orders_per_hour,
        window_seconds=3600,
    )
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    order = await BillingService.create_order(db, user=user, req=payload)
    return build_success_envelope(
        data=order.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.get("/billing/orders")
async def list_my_billing_orders(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    orders = await BillingService.list_user_orders(db, user=user)
    return build_success_envelope(
        data=[o.model_dump(mode="json") for o in orders],
        request_id=request.state.request_id,
    )


@router.get("/billing/orders/{order_id}")
async def get_my_billing_order(
    request: Request,
    order_id: uuid.UUID,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    order = await BillingService.get_user_order(db, user=user, order_id=order_id)
    return build_success_envelope(
        data=order.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/billing/orders/{order_id}/cancel")
async def cancel_my_billing_order(
    request: Request,
    order_id: uuid.UUID,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    order = await BillingService.cancel_user_order(db, user=user, order_id=order_id)
    return build_success_envelope(
        data=order.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.get("/admin/payment-reconciliations")
async def list_admin_reconciliations(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("payments:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    status_filter: str | None = Query(default=None, alias="status"),
) -> dict[str, object]:
    items = await BillingService.list_reconciliations(db, status_filter=status_filter)
    return build_success_envelope(
        data=[i.model_dump(mode="json") for i in items],
        request_id=request.state.request_id,
    )


@router.post("/admin/payment-reconciliations/{item_id}/verify")
async def verify_admin_reconciliation(
    request: Request,
    item_id: uuid.UUID,
    payload: ReconciliationVerifyRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("payments:reconcile"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await BillingService.verify_reconciliation(
        db, actor=ctx, item_id=item_id, req=payload
    )
    return build_success_envelope(
        data=item.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/admin/payment-reconciliations/{item_id}/approve")
async def approve_admin_reconciliation(
    request: Request,
    item_id: uuid.UUID,
    payload: ReconciliationDecisionRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("payments:reconcile"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await BillingService.approve_reconciliation(
        db, actor=ctx, item_id=item_id, note=payload.note
    )
    return build_success_envelope(
        data=item.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/admin/payment-reconciliations/{item_id}/reject")
async def reject_admin_reconciliation(
    request: Request,
    item_id: uuid.UUID,
    payload: ReconciliationDecisionRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("payments:reconcile"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await BillingService.reject_reconciliation(
        db, actor=ctx, item_id=item_id, note=payload.note
    )
    return build_success_envelope(
        data=item.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/admin/payment-reconciliations/import-statement")
async def import_admin_vcb_statement(
    request: Request,
    file: Annotated[UploadFile, File(...)],
    ctx: Annotated[AdminContext, Depends(require_permission("payments:reconcile"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    raw_bytes = await file.read()
    summary = await BillingService.import_bank_statement_csv(
        db,
        actor=ctx,
        filename=file.filename or "statement.csv",
        raw_bytes=raw_bytes,
    )
    return build_success_envelope(
        data=summary.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/admin/orders/{order_id}/refund")
async def refund_admin_order(
    request: Request,
    order_id: uuid.UUID,
    payload: RefundOrderRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("payments:refund"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    order = await BillingService.refund_order(db, actor=ctx, order_id=order_id, req=payload)
    return build_success_envelope(
        data=order.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/billing/webhooks/payos")
async def receive_payos_webhook(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Receive real-time payOS VietQR webhook (authenticated via HMAC-SHA256 signature)."""
    payload = await request.json()
    result = await BillingService.handle_payos_webhook(db, payload=payload)
    return build_success_envelope(data=result, request_id=request.state.request_id)


@router.post("/billing/webhooks/sepay")
async def receive_sepay_webhook(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Receive real-time SePay VietQR webhook (authenticated via Apikey header)."""
    payload = await request.json()
    auth_header = request.headers.get("Authorization", "")
    result = await BillingService.handle_sepay_webhook(
        db, payload=payload, auth_header=auth_header
    )
    return build_success_envelope(data=result, request_id=request.state.request_id)


@router.get("/admin/payment-gateways")
async def list_admin_payment_gateways(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("payments:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """List all payment gateways with cost ranking, webhook URL, and ENV readiness."""
    items = await BillingService.list_gateways(db, only_enabled=False)
    return build_success_envelope(
        data=[i.model_dump(mode="json") for i in items],
        request_id=request.state.request_id,
    )


@router.patch("/admin/payment-gateways/{gateway_code}")
async def update_admin_payment_gateway(
    request: Request,
    gateway_code: str,
    payload: AdminUpdateGatewayRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("feature_flags:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Enable/disable a payment gateway and optionally set it as Primary for checkout."""
    item = await BillingService.admin_update_gateway(
        db, actor=ctx, gateway_code=gateway_code, req=payload
    )
    return build_success_envelope(
        data=item.model_dump(mode="json"),
        request_id=request.state.request_id,
    )
