import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.auth.service import AuthService
from app.modules.career_domain.context_service import CareerContextService
from app.modules.career_domain.governance_service import CareerGovernanceService
from app.modules.career_domain.path_service import CareerPathService
from app.modules.career_domain.schemas import (
    CreateCareerPathEdgeRequest,
    CreateJobRoleRequest,
    CreateOccupationDraftRequest,
    CreateRegulatoryRuleRequest,
    CreateSalaryBenchmarkRequest,
    DecideCareerReviewRequest,
    SubmitCareerReviewRequest,
    UpdateJobRoleRequest,
    UpdateOccupationDraftRequest,
    UpsertUserPositionRequest,
)
from app.modules.career_domain.service import CareerDomainService

router = APIRouter(tags=["Cross-Industry Career Domain (Waves 1-2)"])


@router.get("/career-domain/occupations")
async def list_public_occupations(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    search: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> dict[str, object]:
    res = await CareerDomainService.list_occupations(
        db, search=search, page=page, page_size=page_size
    )
    return build_success_envelope(res.model_dump(mode="json"), request.state.request_id)


@router.get("/career-domain/occupations/{code}/config")
async def get_occupation_config(
    code: str,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await CareerDomainService.get_occupation_config(db, code)
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.get("/career-domain/occupations/{code}/paths")
async def get_occupation_career_path(
    code: str,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    graph = await CareerPathService.get_occupation_path_graph(db, code)
    return build_success_envelope(graph.model_dump(mode="json"), request.state.request_id)


@router.get("/career-domain/job-roles")
async def list_job_roles(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    occupation_code: Annotated[str | None, Query()] = None,
    career_track: Annotated[str | None, Query()] = None,
    search: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    roles = await CareerDomainService.list_job_roles(
        db,
        occupation_code=occupation_code,
        career_track=career_track,
        search=search,
    )
    return build_success_envelope(
        [r.model_dump(mode="json") for r in roles],
        request.state.request_id,
    )


@router.get("/admin/job-roles")
async def admin_list_job_roles(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("master_data:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    occupation_code: Annotated[str | None, Query()] = None,
    career_track: Annotated[str | None, Query()] = None,
    search: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    roles = await CareerDomainService.list_job_roles(
        db,
        occupation_code=occupation_code,
        career_track=career_track,
        search=search,
    )
    return build_success_envelope(
        [r.model_dump(mode="json") for r in roles],
        request.state.request_id,
    )


@router.post("/admin/job-roles", status_code=status.HTTP_201_CREATED)
async def admin_create_job_role(
    payload: CreateJobRoleRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    role = await CareerDomainService.create_job_role(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(role.model_dump(mode="json"), request.state.request_id)


@router.patch("/admin/job-roles/{role_id}")
async def admin_update_job_role(
    role_id: uuid.UUID,
    payload: UpdateJobRoleRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    role = await CareerDomainService.update_job_role(
        db,
        ctx,
        role_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(role.model_dump(mode="json"), request.state.request_id)


@router.delete("/admin/job-roles/{role_id}")
async def admin_delete_job_role(
    role_id: uuid.UUID,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    reason: Annotated[str, Query(min_length=5, max_length=500)] = "Removed via Control Panel",
) -> dict[str, object]:
    res = await CareerDomainService.delete_job_role(
        db,
        ctx,
        role_id,
        reason=reason,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(res, request.state.request_id)


@router.get("/career-domain/job-levels")
async def list_job_levels(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    levels = await CareerDomainService.list_job_levels(db)
    return build_success_envelope(
        [lvl.model_dump(mode="json") for lvl in levels],
        request.state.request_id,
    )


@router.get("/career-domain/me/context")
async def get_my_unified_career_context(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Single Source of Truth: unified user career context across all 9 app modules."""
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    ctx = await CareerContextService.get_user_career_context(db, user)
    return build_success_envelope(ctx.model_dump(mode="json"), request.state.request_id)


@router.put("/career-domain/me/position")
async def upsert_my_career_position(
    payload: UpsertUserPositionRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    pos = await CareerDomainService.upsert_user_position(db, user, payload)
    return build_success_envelope(pos.model_dump(mode="json"), request.state.request_id)


@router.get("/admin/occupations")
async def admin_list_occupations(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("master_data:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    search: Annotated[str | None, Query()] = None,
    status_filter: Annotated[str | None, Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> dict[str, object]:
    res = await CareerDomainService.list_occupations(
        db,
        search=search,
        status_filter=status_filter,
        page=page,
        page_size=page_size,
    )
    return build_success_envelope(res.model_dump(mode="json"), request.state.request_id)


@router.post("/admin/occupations", status_code=status.HTTP_201_CREATED)
async def admin_create_occupation_draft(
    payload: CreateOccupationDraftRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await CareerDomainService.create_occupation_draft(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.patch("/admin/occupations/{occupation_id}")
async def admin_update_occupation_draft(
    occupation_id: uuid.UUID,
    payload: UpdateOccupationDraftRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await CareerDomainService.update_occupation_draft(
        db,
        ctx,
        occupation_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post(
    "/admin/career-paths/{path_version_id}/edges",
    status_code=status.HTTP_201_CREATED,
)
async def admin_add_career_path_edge(
    path_version_id: uuid.UUID,
    payload: CreateCareerPathEdgeRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    edge = await CareerPathService.add_path_edge(
        db,
        ctx,
        path_version_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(edge.model_dump(mode="json"), request.state.request_id)


@router.post("/admin/regulatory-rules", status_code=status.HTTP_201_CREATED)
async def admin_create_regulatory_rule(
    payload: CreateRegulatoryRuleRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    rule = await CareerPathService.create_regulatory_rule(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(rule.model_dump(mode="json"), request.state.request_id)


@router.get("/admin/career-reviews")
async def admin_list_career_reviews(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("master_data:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    status_filter: Annotated[str | None, Query(alias="status")] = None,
) -> dict[str, object]:
    items = await CareerGovernanceService.list_reviews(db, status_filter=status_filter)
    return build_success_envelope(
        [i.model_dump(mode="json") for i in items],
        request.state.request_id,
    )


@router.post("/admin/career-reviews", status_code=status.HTTP_201_CREATED)
async def admin_submit_career_review(
    payload: SubmitCareerReviewRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await CareerGovernanceService.submit_for_review(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.post("/admin/career-reviews/{review_id}/decide")
async def admin_decide_career_review(
    review_id: uuid.UUID,
    payload: DecideCareerReviewRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await CareerGovernanceService.decide_review(
        db,
        ctx,
        review_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)


@router.get("/career-domain/salary-benchmarks")
async def list_salary_benchmarks(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    occupation_id: Annotated[uuid.UUID | None, Query()] = None,
) -> dict[str, object]:
    items = await CareerGovernanceService.list_salary_benchmarks(
        db, occupation_id=occupation_id
    )
    return build_success_envelope(
        [i.model_dump(mode="json") for i in items],
        request.state.request_id,
    )


@router.post("/admin/salary-benchmarks", status_code=status.HTTP_201_CREATED)
async def admin_create_salary_benchmark(
    payload: CreateSalaryBenchmarkRequest,
    request: Request,
    ctx: Annotated[AdminContext, Depends(require_permission("master_data:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    item = await CareerGovernanceService.create_salary_benchmark(
        db,
        ctx,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(item.model_dump(mode="json"), request.state.request_id)
