"""REST API endpoints for Control Panel AI Routing & User Optional BYOK AI Configuration."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.ai_gateway.ollama_admin import (
    OllamaAdminService,
    TestOllamaConnectionRequest,
    UpdateOllamaAdminConfigRequest,
)
from app.modules.ai_gateway.routing_service import (
    AIRoutingService,
    UpdateAIFeatureRouteRequest,
    UpsertAIProviderRequest,
    UpsertUserAIConfigRequest,
)
from app.modules.auth.service import AuthService

router = APIRouter(tags=["AI Gateway Routing & User BYOK Config"])


# ── Control Panel Admin Endpoints (RBAC: ai_governance:read / ai_governance:write) ──


@router.get("/admin/ai-routing/overview")
async def get_admin_ai_routing_overview(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    data = await AIRoutingService.get_admin_overview(db)
    return build_success_envelope(data=data, request_id=request.state.request_id)


@router.post("/admin/ai-routing/providers")
async def admin_upsert_ai_provider(
    request: Request,
    payload: UpsertAIProviderRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await AIRoutingService.admin_upsert_provider(db, ctx, payload)
    return build_success_envelope(
        data=item.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.patch("/admin/ai-routing/features/{feature_code}")
async def admin_update_ai_feature_route(
    request: Request,
    feature_code: str,
    payload: UpdateAIFeatureRouteRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await AIRoutingService.admin_update_feature_route(db, ctx, feature_code, payload)
    return build_success_envelope(
        data=item.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.get("/admin/ollama/config")
async def get_admin_ollama_config(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    data = await OllamaAdminService.get_admin_ollama_config(db)
    return build_success_envelope(data=data, request_id=request.state.request_id)


@router.put("/admin/ollama/config")
async def update_admin_ollama_config(
    request: Request,
    payload: UpdateOllamaAdminConfigRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    data = await OllamaAdminService.update_admin_ollama_config(db, ctx, payload)
    return build_success_envelope(data=data, request_id=request.state.request_id)


@router.post("/admin/ollama/test")
async def test_admin_ollama_connection(
    request: Request,
    payload: TestOllamaConnectionRequest,
    _ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    data = await OllamaAdminService.test_admin_ollama_connection(
        db, model_override=payload.model
    )
    return build_success_envelope(data=data, request_id=request.state.request_id)


@router.post("/admin/ollama/sync-models")
async def sync_admin_ollama_models(
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    data = await OllamaAdminService.sync_installed_models_to_catalog(db, ctx)
    return build_success_envelope(data=data, request_id=request.state.request_id)


# ── User Optional BYOK AI Configuration Endpoints (Strictly user_id scoped) ──


@router.get("/ai-config/catalog")
async def list_public_ai_provider_catalog(
    request: Request,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Return dynamic DB-backed catalog of enabled AI providers & models."""
    items = await AIRoutingService.list_public_catalog(db)
    return build_success_envelope(
        data=[i.model_dump(mode="json") for i in items],
        request_id=request.state.request_id,
    )


@router.get("/ai-config/me")
async def get_my_ai_config(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    cfg = await AIRoutingService.get_user_ai_config(db, user_id=user.id)
    return build_success_envelope(
        data=cfg.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.put("/ai-config/me")
async def upsert_my_ai_config(
    request: Request,
    payload: UpsertUserAIConfigRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    cfg = await AIRoutingService.upsert_user_ai_config(db, user_id=user.id, payload=payload)
    return build_success_envelope(
        data=cfg.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/ai-config/me/test")
async def test_my_ai_config(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    res = await AIRoutingService.test_user_ai_config(db, user_id=user.id)
    return build_success_envelope(data=res, request_id=request.state.request_id)


@router.delete("/ai-config/me")
async def delete_my_ai_config(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    res = await AIRoutingService.delete_user_ai_config(db, user_id=user.id)
    return build_success_envelope(data=res, request_id=request.state.request_id)
