import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AppException, build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.admin.backup_schemas import (
    BackupPolicyUpdateRequest,
    PruneBackupsRequest,
    RestoreRequest,
    RunBackupRequest,
)
from app.modules.admin.backup_service import DatabaseBackupService
from app.modules.admin.rbac import (
    AdminContext,
    require_permission,
    resolve_admin_context,
)
from app.modules.admin.schemas import (
    AdminMePermissionsResponse,
    AssignRoleRequest,
    CreateConfigVersionRequest,
    RevokeRoleRequest,
    RollbackRequest,
    ToggleFeatureFlagRequest,
    UpsertFeatureFlagRequest,
)
from app.modules.admin.service import AdminService
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/admin", tags=["Enterprise Control Panel"])


@router.get("/me/permissions")
async def get_my_admin_permissions(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Return active roles & permissions for the current admin; candidates receive 403."""
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    ctx = await resolve_admin_context(db, user)
    if not ctx.roles:
        raise AppException(
            code="ADMIN_FORBIDDEN",
            message="Platform administrator role is required to access /admin.",
            status_code=status.HTTP_403_FORBIDDEN,
        )
    data = AdminMePermissionsResponse(
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        roles=sorted(ctx.roles),
        permissions=sorted(ctx.permissions),
    )
    return build_success_envelope(data.model_dump(mode="json"), request.state.request_id)


@router.get("/dashboard/summary")
async def get_admin_dashboard_summary(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("admin.dashboard:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    summary = await AdminService.get_dashboard_summary(db)
    return build_success_envelope(summary.model_dump(mode="json"), request.state.request_id)


@router.get("/roles")
async def list_rbac_roles(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("rbac.roles:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    roles = await AdminService.list_roles(db)
    return build_success_envelope(
        [r.model_dump(mode="json") for r in roles],
        request.state.request_id,
    )


@router.get("/users")
async def list_platform_users(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("users:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    search: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> dict[str, object]:
    result = await AdminService.list_users(db, search=search, page=page, page_size=page_size)
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.get("/role-assignments")
async def list_role_assignments(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("rbac.roles:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    items = await AdminService.list_role_assignments(db)
    return build_success_envelope(
        [item.model_dump(mode="json") for item in items],
        request.state.request_id,
    )


@router.post("/role-assignments", status_code=status.HTTP_201_CREATED)
async def assign_admin_role(
    payload: AssignRoleRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("rbac.roles:assign"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await AdminService.assign_role(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post("/role-assignments/{assignment_id}/revoke")
async def revoke_admin_role(
    assignment_id: uuid.UUID,
    payload: RevokeRoleRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("rbac.roles:assign"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    res = await AdminService.revoke_role(
        db,
        ctx,
        assignment_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(res, request.state.request_id)


@router.get("/feature-flags")
async def list_feature_flags(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("feature_flags:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    flags = await AdminService.list_feature_flags(db)
    return build_success_envelope(
        [f.model_dump(mode="json") for f in flags],
        request.state.request_id,
    )


@router.post("/feature-flags", status_code=status.HTTP_201_CREATED)
async def upsert_feature_flag(
    payload: UpsertFeatureFlagRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("feature_flags:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    flag = await AdminService.upsert_feature_flag(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(flag.model_dump(mode="json"), request.state.request_id)


@router.patch("/feature-flags/{flag_key}")
async def toggle_feature_flag(
    flag_key: str,
    payload: ToggleFeatureFlagRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("feature_flags:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    flag = await AdminService.toggle_feature_flag(
        db,
        ctx,
        flag_key,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(flag.model_dump(mode="json"), request.state.request_id)


@router.post("/feature-flags/{flag_key}/rollback")
async def rollback_feature_flag(
    flag_key: str,
    payload: RollbackRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("feature_flags:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    flag = await AdminService.rollback_feature_flag(
        db,
        ctx,
        flag_key,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(flag.model_dump(mode="json"), request.state.request_id)


@router.get("/configs")
async def list_dynamic_configs(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("configs:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    category: Annotated[str | None, Query()] = None,
    active_only: Annotated[bool, Query()] = True,
) -> dict[str, object]:
    items = await AdminService.list_configs(db, category=category, active_only=active_only)
    return build_success_envelope(
        [item.model_dump(mode="json") for item in items],
        request.state.request_id,
    )


@router.post("/configs", status_code=status.HTTP_201_CREATED)
async def create_dynamic_config_version(
    payload: CreateConfigVersionRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("configs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await AdminService.create_config_version(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post("/configs/{config_key}/rollback/{target_version}")
async def rollback_dynamic_config(
    config_key: str,
    target_version: int,
    payload: RollbackRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("configs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await AdminService.rollback_config_version(
        db,
        ctx,
        config_key,
        target_version,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.get("/audit-logs")
async def list_admin_audit_logs(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("audit_logs:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    action: Annotated[str | None, Query()] = None,
    resource_type: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 30,
) -> dict[str, object]:
    result = await AdminService.list_audit_events(
        db,
        action=action,
        resource_type=resource_type,
        page=page,
        page_size=page_size,
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.get("/ai-ops/summary")
async def get_admin_ai_ops_summary(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("ai_governance:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    billing_month: Annotated[str | None, Query(pattern=r"^\d{4}-\d{2}$")] = None,
) -> dict[str, object]:
    """Return AI FinOps metrics, model/feature breakdown, and 20%/25% revenue cost alerts."""
    summary = await AdminService.get_ai_ops_summary(db, billing_month=billing_month)
    return build_success_envelope(summary.model_dump(mode="json"), request.state.request_id)


@router.get("/revenue/summary")
async def get_admin_revenue_summary(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("payments:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    billing_month: Annotated[str | None, Query(pattern=r"^\d{4}-\d{2}$")] = None,
) -> dict[str, object]:
    """Return Revenue Analytics separating Cash Collected, Recognized Revenue, MRR & Refunds."""
    summary = await AdminService.get_revenue_analytics(db, billing_month=billing_month)
    return build_success_envelope(summary.model_dump(mode="json"), request.state.request_id)


@router.get("/revenue/export")
async def export_admin_revenue_csv(
    _ctx: Annotated[AdminContext, Depends(require_permission("payments:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    billing_month: Annotated[str | None, Query(pattern=r"^\d{4}-\d{2}$")] = None,
) -> Response:
    """Export Finance CSV reconciled with Payment Ledger in Asia/Ho_Chi_Minh display timezone."""
    filename, csv_body = await AdminService.export_revenue_ledger_csv(
        db, billing_month=billing_month
    )
    return Response(
        content=csv_body,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/backups/overview")
async def get_admin_backups_overview(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("configs:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Return database backup policy, archives, retention window, and storage security."""
    overview = await DatabaseBackupService.get_overview(db)
    return build_success_envelope(overview.model_dump(mode="json"), request.state.request_id)


@router.put("/backups/policy")
async def update_admin_backups_policy(
    request: Request,
    payload: BackupPolicyUpdateRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("configs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Update versioned database backup schedule (23:55 daily, day 1 master, 2-month retention)."""
    policy, version = await DatabaseBackupService.update_policy(
        db, payload=payload, actor_id=ctx.user_id
    )
    return build_success_envelope(
        {"policy": policy.model_dump(mode="json"), "policy_version": version},
        request.state.request_id,
    )


@router.post("/backups/run")
async def trigger_admin_database_backup(
    request: Request,
    payload: RunBackupRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("configs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Trigger an encrypted Master Backup or Daily Incremental Delta Backup immediately."""
    artifact = await DatabaseBackupService.run_backup(
        db, payload=payload, actor_id=ctx.user_id
    )
    return build_success_envelope(artifact.model_dump(mode="json"), request.state.request_id)


@router.post("/backups/prune")
async def prune_admin_database_backups(
    request: Request,
    payload: PruneBackupsRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("configs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Delete monthly backup buckets older than the configured 2-month rolling retention window."""
    result = await DatabaseBackupService.prune_old_backups(
        db, payload=payload, actor_id=ctx.user_id
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post("/backups/restore")
async def restore_admin_database_step_by_step(
    request: Request,
    payload: RestoreRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("configs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Execute strict Step-by-Step Restore (Step 1: Master -> Step 2: Daily Deltas)."""
    if payload.mode == "live_replace" and "super_admin" not in ctx.roles:
        raise AppException(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="SUPER_ADMIN_REQUIRED_FOR_LIVE_RESTORE",
            message="Chỉ Super Admin mới có quyền khôi phục ghi đè trực tiếp vào cơ sở dữ liệu.",
        )
    result = await DatabaseBackupService.restore_step_by_step(
        db, payload=payload, actor_id=ctx.user_id
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)
