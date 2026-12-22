"""REST API endpoints for Vietnam 2-tier administrative divisions & Industrial Zones."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.location.service import (
    BulkImportWardsRequest,
    LocationService,
    UpsertIndustrialZoneRequest,
    UpsertWardRequest,
)

router = APIRouter(prefix="/locations", tags=["Vietnam 2-Tier Locations & KCN"])


@router.get("/provinces")
async def list_provinces(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    q: str | None = Query(default=None, max_length=100),
) -> dict:
    data = await LocationService.list_provinces(db, q=q)
    return build_success_envelope(data, request.state.request_id)


@router.get("/wards")
async def list_wards(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    province_code: str | None = Query(default=None, max_length=16),
    q: str | None = Query(default=None, max_length=100),
) -> dict:
    data = await LocationService.list_wards(db, province_code=province_code, q=q)
    return build_success_envelope(data, request.state.request_id)


@router.get("/industrial-zones")
async def list_industrial_zones(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    province_code: str | None = Query(default=None, max_length=16),
    q: str | None = Query(default=None, max_length=100),
) -> dict:
    data = await LocationService.list_industrial_zones(db, province_code=province_code, q=q)
    return build_success_envelope(data, request.state.request_id)


@router.get("/admin/summary")
async def get_admin_location_summary(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("master_data:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await LocationService.get_admin_summary(db)
    return build_success_envelope(data, request.state.request_id)


@router.post("/admin/wards")
async def upsert_admin_ward(
    request: Request,
    payload: UpsertWardRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await LocationService.upsert_ward(db, ctx, payload)
    return build_success_envelope(data, request.state.request_id)


@router.post("/admin/industrial-zones")
async def upsert_admin_industrial_zone(
    request: Request,
    payload: UpsertIndustrialZoneRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await LocationService.upsert_industrial_zone(db, ctx, payload)
    return build_success_envelope(data, request.state.request_id)


@router.post("/admin/import-wards")
async def bulk_import_admin_wards(
    request: Request,
    payload: BulkImportWardsRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await LocationService.bulk_import_wards(db, ctx, payload)
    return build_success_envelope(data, request.state.request_id)
