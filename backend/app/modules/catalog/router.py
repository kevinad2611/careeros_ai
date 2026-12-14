import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.catalog.schemas import (
    PlanLifecycleActionRequest,
    PlanVersionCreateRequest,
    PlanVersionUpdateRequest,
)
from app.modules.catalog.service import PlanCatalogService

router = APIRouter(tags=["Plan Catalog & Entitlements"])


@router.get("/catalog/plans")
async def list_public_plans(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Public published plan catalog (for Pricing & Checkout preview)."""
    items = await PlanCatalogService.list_public_published_plans(db)
    return build_success_envelope(
        [item.model_dump(mode="json") for item in items],
        request.state.request_id,
    )


@router.get("/admin/plans")
async def list_admin_plan_versions(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("plans:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    plan_code: Annotated[str | None, Query()] = None,
    status_filter: Annotated[str | None, Query(alias="status")] = None,
) -> dict[str, object]:
    items = await PlanCatalogService.list_plan_versions(
        db, plan_code=plan_code, status_filter=status_filter
    )
    return build_success_envelope(
        [item.model_dump(mode="json") for item in items],
        request.state.request_id,
    )


@router.post("/admin/plans", status_code=status.HTTP_201_CREATED)
async def create_plan_draft(
    payload: PlanVersionCreateRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("plans:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await PlanCatalogService.create_draft_version(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.patch("/admin/plans/{plan_version_id}")
async def update_plan_draft(
    plan_version_id: uuid.UUID,
    payload: PlanVersionUpdateRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("plans:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await PlanCatalogService.update_draft_version(
        db,
        ctx,
        plan_version_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post("/admin/plans/{plan_version_id}/submit")
async def submit_plan_version(
    plan_version_id: uuid.UUID,
    payload: PlanLifecycleActionRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("plans:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await PlanCatalogService.submit_for_approval(
        db,
        ctx,
        plan_version_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post("/admin/plans/{plan_version_id}/approve")
async def approve_plan_version(
    plan_version_id: uuid.UUID,
    payload: PlanLifecycleActionRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("plans:approve"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await PlanCatalogService.approve_plan_version(
        db,
        ctx,
        plan_version_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post("/admin/plans/{plan_version_id}/publish")
async def publish_plan_version(
    plan_version_id: uuid.UUID,
    payload: PlanLifecycleActionRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("plans:publish"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await PlanCatalogService.publish_plan_version(
        db,
        ctx,
        plan_version_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post("/admin/plans/{plan_version_id}/archive")
async def archive_plan_version(
    plan_version_id: uuid.UUID,
    payload: PlanLifecycleActionRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("plans:publish"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await PlanCatalogService.archive_plan_version(
        db,
        ctx,
        plan_version_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)
