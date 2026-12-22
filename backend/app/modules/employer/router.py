"""REST API endpoints for Phase 12: Multi-Tenant Employer Portal, RBAC, Jobs & B2B Billing."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Query, Request, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.admin.rbac import AdminContext, require_permission
from app.modules.auth.service import AuthService
from app.modules.employer.billing_service import (
    ConfirmB2BOrderRequest,
    CreateB2BOrderRequest,
    EmployerBillingService,
)
from app.modules.employer.gpkd_kyc import EmployerGpkdKycService
from app.modules.employer.job_service import EmployerJobService, UpsertJobPostingRequest
from app.modules.employer.service import (
    AdminReviewKycRequest,
    CandidateRespondRequest,
    CreateInvitationRequest,
    EmployerService,
    RegisterEmployerRequest,
    UpdateInvitationOutcomeRequest,
)
from app.modules.employer.tenant_rbac import (
    EMPLOYER_ROLE_CATALOG,
    CreateEmployerTeamMemberRequest,
    EmployerAuthAndTeamService,
    EmployerContext,
    EmployerPublicRegisterRequest,
    EmployerStep1RegisterRequest,
    UpdateEmployerTeamMemberRequest,
    require_employer_permission,
)

router = APIRouter(prefix="/employer", tags=["Employer Portal & Local Hiring"])


# ── Public B2B Employer Registration (Isolated from Candidate Signup) ──


@router.post("/auth/register-account")
async def register_employer_account_step1(
    request: Request,
    payload: EmployerStep1RegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """Step 1: Register Employer login account only; Step 2 completes company & GPKD eKYC."""
    data = await EmployerAuthAndTeamService.register_employer_account_step1(db, payload)
    return build_success_envelope(data, request.state.request_id)


@router.post("/auth/register")
async def register_employer_public(
    request: Request,
    payload: EmployerPublicRegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerAuthAndTeamService.register_employer_owner(db, payload)
    return build_success_envelope(data, request.state.request_id)


# ── Authenticated Employer Tenant Context & Company Profile ──


@router.get("/me/context")
async def get_my_employer_context(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("company:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    emp_data = await EmployerService.get_my_employer(db, ctx.user, employer=ctx.employer)
    return build_success_envelope(
        {
            "employer": emp_data,
            "member": {
                "id": str(ctx.member.id),
                "role": ctx.role,
                "department": ctx.member.department,
                "full_name": ctx.user.full_name,
                "email": ctx.user.email,
            },
            "permissions": sorted(ctx.permissions),
            "role_catalog": EMPLOYER_ROLE_CATALOG,
        },
        request.state.request_id,
    )


@router.get("/me")
async def get_my_employer_account(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("company:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerService.get_my_employer(db, ctx.user, employer=ctx.employer)
    return build_success_envelope(data, request.state.request_id)


@router.put("/me")
async def register_or_update_employer_account(
    request: Request,
    payload: RegisterEmployerRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("company:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerService.register_or_update_employer(db, ctx.user, payload)
    return build_success_envelope(data, request.state.request_id)


@router.post("/kyc/upload-gpkd")
async def upload_employer_gpkd_for_ekyc(
    request: Request,
    file: Annotated[UploadFile, File(...)],
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("company:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """Upload Business License (GPKD/ERC PDF or image), extract fields, and auto-verify."""
    raw = await file.read()
    data = await EmployerGpkdKycService.upload_and_verify_gpkd(
        db,
        ctx.user,
        ctx.employer,
        file_name=file.filename or "gpkd.pdf",
        data=raw,
    )
    return build_success_envelope(data, request.state.request_id)


@router.post("/kyc/reverify")
async def reverify_employer_gpkd(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("company:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """Re-run cross-match against previously uploaded GPKD after fixing profile fields."""
    data = await EmployerGpkdKycService.reverify_against_uploaded_gpkd(db, ctx.user, ctx.employer)
    return build_success_envelope(data, request.state.request_id)


# ── Employer Organization Team & Hierarchical RBAC ──


@router.get("/team/members")
async def list_employer_team_members(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("team:manage"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerAuthAndTeamService.list_team_members(db, ctx)
    return build_success_envelope(data, request.state.request_id)


@router.post("/team/members")
async def create_employer_team_member(
    request: Request,
    payload: CreateEmployerTeamMemberRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("team:manage"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerAuthAndTeamService.create_team_member(db, ctx, payload)
    return build_success_envelope(data, request.state.request_id)


@router.patch("/team/members/{member_id}")
async def update_employer_team_member(
    request: Request,
    member_id: uuid.UUID,
    payload: UpdateEmployerTeamMemberRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("team:manage"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerAuthAndTeamService.update_team_member(db, ctx, member_id, payload)
    return build_success_envelope(data, request.state.request_id)


# ── Job Postings & Deterministic Candidate Matching (Tenant-Isolated) ──


@router.get("/jobs")
async def list_employer_job_postings(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("jobs:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerJobService.list_employer_jobs(db, ctx.user, employer=ctx.employer)
    return build_success_envelope(data, request.state.request_id)


@router.post("/jobs")
async def create_employer_job_posting(
    request: Request,
    payload: UpsertJobPostingRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("jobs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerJobService.create_job(db, ctx.user, payload, employer=ctx.employer)
    return build_success_envelope(data, request.state.request_id)


@router.put("/jobs/{job_id}")
async def update_employer_job_posting(
    request: Request,
    job_id: uuid.UUID,
    payload: UpsertJobPostingRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("jobs:write"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerJobService.update_job(db, ctx.user, job_id, payload, employer=ctx.employer)
    return build_success_envelope(data, request.state.request_id)


@router.get("/jobs/{job_id}/matched-candidates")
async def get_matched_candidates_for_job(
    request: Request,
    job_id: uuid.UUID,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("candidates:search"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    strict_tier: bool = Query(default=True),
    strict_licenses: bool = Query(default=False),
) -> dict:
    data = await EmployerJobService.match_candidates_for_job(
        db,
        ctx.user,
        job_id,
        employer=ctx.employer,
        strict_tier=strict_tier,
        strict_licenses=strict_licenses,
    )
    return build_success_envelope(data, request.state.request_id)


@router.get("/candidates")
async def search_local_candidates(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("candidates:search"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    province_code: str | None = Query(default=None, max_length=16),
    ward_code: str | None = Query(default=None, max_length=24),
    industrial_zone_code: str | None = Query(default=None, max_length=48),
    radius_km: int = Query(default=30, ge=0, le=200),
    worker_tier: str | None = Query(default=None, max_length=32),
    skill_code: str | None = Query(default=None, max_length=64),
    license_code: str | None = Query(default=None, max_length=64),
) -> dict:
    data = await EmployerService.search_local_candidates(
        db,
        ctx.user,
        employer=ctx.employer,
        province_code=province_code,
        ward_code=ward_code,
        industrial_zone_code=industrial_zone_code,
        radius_km=radius_km,
        worker_tier=worker_tier,
        skill_code=skill_code,
        license_code=license_code,
    )
    return build_success_envelope(data, request.state.request_id)


@router.get("/invitations")
async def list_employer_invitations(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("invitations:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerService.list_employer_invitations(db, ctx.user, employer=ctx.employer)
    return build_success_envelope(data, request.state.request_id)


@router.post("/invitations")
async def send_interview_invitation(
    request: Request,
    payload: CreateInvitationRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("invitations:send"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerService.send_invitation(db, ctx.user, payload, employer=ctx.employer)
    return build_success_envelope(data, request.state.request_id)


@router.patch("/invitations/{invitation_id}/outcome")
async def update_invitation_outcome(
    request: Request,
    invitation_id: uuid.UUID,
    payload: UpdateInvitationOutcomeRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("invitations:outcome"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerService.update_invitation_outcome(
        db, ctx.user, invitation_id, payload, employer=ctx.employer
    )
    return build_success_envelope(data, request.state.request_id)


# ── B2B Billing & Credit Wallet (Tenant-Isolated) ──


@router.get("/billing/overview")
async def get_employer_b2b_billing_overview(
    request: Request,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("company:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerBillingService.get_billing_overview(db, ctx.user, employer=ctx.employer)
    return build_success_envelope(data, request.state.request_id)


@router.post("/billing/orders")
async def create_employer_b2b_order(
    request: Request,
    payload: CreateB2BOrderRequest,
    ctx: Annotated[EmployerContext, Depends(require_employer_permission("billing:manage"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerBillingService.create_b2b_order(
        db, ctx.user, payload, employer=ctx.employer
    )
    return build_success_envelope(data, request.state.request_id)


# ── Candidate Inbox (Worker Side — Strictly Scoped to candidate_user_id) ──


@router.get("/candidate/invitations")
async def list_my_received_invitations(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    data = await EmployerService.list_candidate_invitations(db, user)
    return build_success_envelope(data, request.state.request_id)


@router.post("/candidate/invitations/{invitation_id}/respond")
async def respond_to_received_invitation(
    request: Request,
    invitation_id: uuid.UUID,
    payload: CandidateRespondRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    data = await EmployerService.candidate_respond_invitation(db, user, invitation_id, payload)
    return build_success_envelope(data, request.state.request_id)


# ── Control Panel Admin Endpoints ──


@router.get("/admin/orders")
async def list_admin_b2b_orders(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("payments:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerBillingService.list_admin_b2b_orders(db)
    return build_success_envelope(data, request.state.request_id)


@router.post("/admin/orders/{order_id}/confirm-paid")
async def admin_confirm_b2b_order_paid(
    request: Request,
    order_id: uuid.UUID,
    payload: ConfirmB2BOrderRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("payments:reconcile"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerBillingService.admin_confirm_order_paid(db, ctx, order_id, payload)
    return build_success_envelope(data, request.state.request_id)


@router.get("/admin/accounts")
async def list_admin_employer_accounts(
    request: Request,
    _ctx: Annotated[AdminContext, Depends(require_permission("users:read"))],
    db: Annotated[AsyncSession, Depends(get_db)],
    kyc_status: str | None = Query(default=None, max_length=24),
) -> dict:
    data = await EmployerService.list_admin_employers(db, kyc_status=kyc_status)
    return build_success_envelope(data, request.state.request_id)


@router.post("/admin/accounts/{employer_id}/kyc")
async def review_admin_employer_kyc(
    request: Request,
    employer_id: uuid.UUID,
    payload: AdminReviewKycRequest,
    ctx: Annotated[AdminContext, Depends(require_permission("users:manage"))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    data = await EmployerService.review_employer_kyc(db, ctx, employer_id, payload)
    return build_success_envelope(data, request.state.request_id)
