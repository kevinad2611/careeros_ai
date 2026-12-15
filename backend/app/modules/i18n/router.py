import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AppException, build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.auth.service import AuthService
from app.modules.i18n.models import TranslationJob
from app.modules.i18n.schemas import (
    LocalePreferencesRequest,
    SaveSourceContentRequest,
    UpdateTranslationReviewRequest,
)
from app.modules.i18n.service import BilingualContentService

router = APIRouter(prefix="/i18n", tags=["Bilingual Content Engine"])


@router.get("/preferences")
async def get_my_locale_preferences(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    prefs = await BilingualContentService.get_locale_preferences(db, user=user)
    return build_success_envelope(
        data=prefs.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.patch("/preferences")
async def update_my_locale_preferences(
    request: Request,
    payload: LocalePreferencesRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    prefs = await BilingualContentService.update_locale_preferences(db, user=user, req=payload)
    return build_success_envelope(
        data=prefs.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/content/source")
async def save_vietnamese_source_content(
    request: Request,
    payload: SaveSourceContentRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    res = await BilingualContentService.save_vietnamese_source(db, user=user, req=payload)
    return build_success_envelope(
        data=res.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.get("/content/{entity_type}/{entity_id}/{field_name}")
async def get_localized_content_field(
    request: Request,
    entity_type: str,
    entity_id: uuid.UUID,
    field_name: str,
    _current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    locale: Literal["vi", "en"] = Query(default="vi"),
) -> dict[str, object]:
    field = await BilingualContentService.get_localized_field(
        db,
        entity_type=entity_type,
        entity_id=entity_id,
        field_name=field_name,
        locale=locale,
    )
    return build_success_envelope(
        data=field.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.put("/content/{entity_type}/{entity_id}/{field_name}/en")
async def update_english_translation_review(
    request: Request,
    entity_type: str,
    entity_id: uuid.UUID,
    field_name: str,
    payload: UpdateTranslationReviewRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    field = await BilingualContentService.update_user_translation_override(
        db,
        user=user,
        entity_type=entity_type,
        entity_id=entity_id,
        field_name=field_name,
        req=payload,
    )
    return build_success_envelope(
        data=field.model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.get("/jobs/{job_id}")
async def get_translation_job_status(
    request: Request,
    job_id: uuid.UUID,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    job = await db.scalar(
        select(TranslationJob).where(
            TranslationJob.id == job_id,
            TranslationJob.requested_by == user.id,
        )
    )
    if job is None:
        raise AppException(
            code="TRANSLATION_JOB_NOT_FOUND",
            message="Translation job not found.",
            status_code=404,
        )
    return build_success_envelope(
        data=BilingualContentService._map_job(job).model_dump(mode="json"),
        request_id=request.state.request_id,
    )


@router.post("/jobs/{job_id}/retry")
async def retry_my_translation_job(
    request: Request,
    job_id: uuid.UUID,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    job = await BilingualContentService.retry_translation_job(db, user=user, job_id=job_id)
    return build_success_envelope(
        data=job.model_dump(mode="json"),
        request_id=request.state.request_id,
    )
