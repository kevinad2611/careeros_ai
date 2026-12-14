import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.taxonomy.schemas import (
    TaxonomyAliasCreateRequest,
    TaxonomyNodeCreateRequest,
    TaxonomyNodeUpdateRequest,
)
from app.modules.taxonomy.service import TaxonomyMasterService

router = APIRouter(prefix="/admin/taxonomy", tags=["Admin Master Data Taxonomy"])


@router.get("")
async def get_admin_taxonomy(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("master_data:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    summary = await TaxonomyMasterService.get_admin_summary(db)
    return build_success_envelope(
        data=summary.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/nodes")
async def create_admin_taxonomy_node(
    request: Request,
    payload: TaxonomyNodeCreateRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    node = await TaxonomyMasterService.create_node(db, actor=ctx, req=payload)
    return build_success_envelope(
        data=node.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.patch("/nodes/{node_id}")
async def update_admin_taxonomy_node(
    request: Request,
    node_id: uuid.UUID,
    payload: TaxonomyNodeUpdateRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    node = await TaxonomyMasterService.update_node(db, actor=ctx, node_id=node_id, req=payload)
    return build_success_envelope(
        data=node.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.delete("/nodes/{node_id}")
async def delete_admin_taxonomy_node(
    request: Request,
    node_id: uuid.UUID,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    result = await TaxonomyMasterService.delete_node(db, actor=ctx, node_id=node_id)
    return build_success_envelope(data=result, request_id=request.state.request_id)


@router.post("/aliases")
async def create_admin_taxonomy_alias(
    request: Request,
    payload: TaxonomyAliasCreateRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    alias = await TaxonomyMasterService.create_alias(db, actor=ctx, req=payload)
    return build_success_envelope(
        data=alias.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.delete("/aliases/{alias_id}")
async def delete_admin_taxonomy_alias(
    request: Request,
    alias_id: uuid.UUID,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    result = await TaxonomyMasterService.delete_alias(db, actor=ctx, alias_id=alias_id)
    return build_success_envelope(data=result, request_id=request.state.request_id)
