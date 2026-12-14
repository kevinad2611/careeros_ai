import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.core.rate_limit import rate_limit_dependency
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.auth.service import AuthService
from app.modules.resume.schemas import (
    CoverLetterGenerateRequest,
    JDSuggestionSyncRequest,
    ResumeAnalyzeRequest,
    ResumeGenerateFromProfileRequest,
    ResumeJDMatchRequest,
)
from app.modules.resume.service import ResumeService
from app.modules.subscription.quota import require_ai_quota

router = APIRouter(prefix="/resume", tags=["Resume Analyzer"])
ai_resume_rate_limit = rate_limit_dependency(scope="ai_resume", max_requests=10, window_seconds=60)


def get_resume_service() -> ResumeService:
    return ResumeService()


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    request: Request,
    file: Annotated[UploadFile, File(...)],
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    file_bytes = await file.read()
    result = await service.upload_resume(
        db,
        user,
        file_name=file.filename or "resume.pdf",
        data=file_bytes,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post("/analyze", dependencies=[Depends(ai_resume_rate_limit), Depends(require_ai_quota)])
async def analyze_resume(
    payload: ResumeAnalyzeRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await service.analyze_resume(
        db,
        user,
        resume_id=payload.resume_id,
        target_role=payload.target_role,
        language=payload.language,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post(
    "/generate-from-profile",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(ai_resume_rate_limit), Depends(require_ai_quota)],
)
async def generate_resume_from_profile(
    payload: ResumeGenerateFromProfileRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await service.generate_from_profile(
        db,
        user,
        target_role=payload.target_role,
        language=payload.language,
        include_avatar=payload.include_avatar,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post("/match-jd", dependencies=[Depends(ai_resume_rate_limit), Depends(require_ai_quota)])
async def match_resume_with_jd(
    payload: ResumeJDMatchRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await service.match_resume_with_jd(
        db,
        user,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post(
    "/cover-letter",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(ai_resume_rate_limit), Depends(require_ai_quota)],
)
async def generate_cover_letter(
    payload: CoverLetterGenerateRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await service.generate_cover_letter(
        db,
        user,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.get("/cover-letters")
async def list_cover_letters(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    items = await service.list_cover_letters(db, user.id)
    return build_success_envelope(
        [item.model_dump(mode="json") for item in items],
        request.state.request_id,
    )


@router.get("")
async def list_resumes(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    items = await service.list_resumes(db, user.id)
    return build_success_envelope(
        [item.model_dump(mode="json") for item in items],
        request.state.request_id,
    )


@router.get("/jd-matches/{match_id}")
async def get_jd_match(
    match_id: uuid.UUID,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await service.get_jd_match(db, user.id, match_id)
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.post("/jd-matches/{match_id}/suggestions/{suggestion_id}/sync")
async def sync_jd_suggestion_to_profile(
    match_id: uuid.UUID,
    suggestion_id: uuid.UUID,
    payload: JDSuggestionSyncRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    """Apply a grounded JD rewrite into the Profile (Summary or one Experience). 0 AI credits."""
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    result = await service.sync_jd_suggestion(
        db,
        user,
        match_id,
        suggestion_id,
        payload,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(result.model_dump(mode="json"), request.state.request_id)


@router.get("/{resume_id}/jd-matches")
async def list_resume_jd_matches(
    resume_id: uuid.UUID,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    items = await service.list_jd_matches(db, user.id, resume_id)
    return build_success_envelope(
        [item.model_dump(mode="json") for item in items],
        request.state.request_id,
    )


@router.get("/{resume_id}")
async def get_resume_detail(
    resume_id: uuid.UUID,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    detail = await service.get_resume_detail(db, user.id, resume_id)
    return build_success_envelope(detail.model_dump(mode="json"), request.state.request_id)
