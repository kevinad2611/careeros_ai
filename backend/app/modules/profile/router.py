from typing import Annotated

from fastapi import APIRouter, Depends, File, Request, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.core.storage import R2StorageClient
from app.modules.auth.service import AuthService
from app.modules.profile.schemas import ProfileUpdateRequest
from app.modules.profile.service import ProfileService
from app.modules.taxonomy.service import TaxonomyMasterService

router = APIRouter(prefix="/users", tags=["User Profile"])


def get_storage_client() -> R2StorageClient:
    return R2StorageClient()


@router.get("/career-taxonomy")
async def get_career_taxonomy(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    """Return the active 3-level bilingual (VI/EN) career taxonomy tree from Master Data."""
    groups = await TaxonomyMasterService.get_public_tree(db)
    return build_success_envelope(
        {"groups": groups},
        request.state.request_id,
    )


@router.get("/profile")
async def get_profile(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    profile = await ProfileService.get_full_profile(db, user)
    return build_success_envelope(profile.model_dump(mode="json"), request.state.request_id)


@router.put("/profile")
async def update_profile(
    payload: ProfileUpdateRequest,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    profile = await ProfileService.update_full_profile(
        db,
        user,
        payload,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return build_success_envelope(profile.model_dump(mode="json"), request.state.request_id)


@router.post("/profile/avatar")
async def upload_profile_avatar(
    request: Request,
    file: Annotated[UploadFile, File(...)],
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    storage: Annotated[R2StorageClient, Depends(get_storage_client)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    file_bytes = await file.read()
    profile = await ProfileService.upload_avatar(
        db,
        user,
        file_bytes,
        storage_client=storage,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(profile.model_dump(mode="json"), request.state.request_id)


@router.delete("/profile/avatar")
async def delete_profile_avatar(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    storage: Annotated[R2StorageClient, Depends(get_storage_client)],
) -> dict[str, object]:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    profile = await ProfileService.delete_avatar(
        db,
        user,
        storage_client=storage,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return build_success_envelope(profile.model_dump(mode="json"), request.state.request_id)
