from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import AppException, build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.auth.service import AuthService
from app.modules.subscription.schemas import (
    CheckoutRequest,
    DevCompletePaymentRequest,
    MomoWebhookPayload,
)
from app.modules.subscription.service import SubscriptionService

router = APIRouter(prefix="/subscription", tags=["Subscription & Billing"])


@router.get("/status")
async def get_subscription_status(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await SubscriptionService.get_subscription_status(db, user.id)
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post("/checkout")
async def create_checkout(
    payload: CheckoutRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await SubscriptionService.create_checkout(
        db,
        user,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


if get_settings().app_env == "development":

    @router.post("/dev/complete-payment")
    async def dev_complete_payment(
        payload: DevCompletePaymentRequest,
        request: Request,
        current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
        db: Annotated[AsyncSession, Depends(get_db)],
    ) -> dict[str, object]:
        if get_settings().app_env != "development":
            raise AppException(
                code="DEV_ENDPOINT_DISABLED",
                message="Development payment completion is disabled outside development.",
                status_code=403,
            )
        user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
        result = await SubscriptionService.dev_complete_payment(
            db,
            user,
            payload,
            ip_address=request.client.host if request.client else None,
        )
        return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post("/webhook/vnpay")
async def vnpay_webhook(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    params: dict[str, str] = {k: str(v) for k, v in request.query_params.items()}
    if not params:
        body = await request.json()
        if isinstance(body, dict):
            params = {str(k): str(v) for k, v in body.items()}

    result = await SubscriptionService.handle_vnpay_webhook(
        db,
        params,
        ip_address=request.client.host if request.client else None,
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post("/webhook/momo")
async def momo_webhook(
    payload: MomoWebhookPayload,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    result = await SubscriptionService.handle_momo_webhook(
        db,
        payload,
        ip_address=request.client.host if request.client else None,
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)
