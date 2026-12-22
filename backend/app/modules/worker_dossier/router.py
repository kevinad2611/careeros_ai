"""REST API endpoints for Phase 12 Stage 2: Worker Dossier & Legal PDF Export."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import build_success_envelope
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.auth.service import AuthService
from app.modules.worker_dossier.service import (
    ExportWorkerPdfRequest,
    ToggleOpenToWorkRequest,
    UpsertWorkerDossierRequest,
    WorkerDossierService,
)

router = APIRouter(prefix="/worker-dossier", tags=["Worker Dossier & VN Legal PDF"])


@router.get("/me")
async def get_my_worker_dossier(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    data = await WorkerDossierService.get_my_dossier(db, user)
    return build_success_envelope(data, request.state.request_id)


@router.put("/me")
async def upsert_my_worker_dossier(
    request: Request,
    payload: UpsertWorkerDossierRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    data = await WorkerDossierService.upsert_my_dossier(db, user, payload)
    return build_success_envelope(data, request.state.request_id)


@router.patch("/me/open-to-work")
async def toggle_my_open_to_work(
    request: Request,
    payload: ToggleOpenToWorkRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    data = await WorkerDossierService.toggle_open_to_work(db, user, payload)
    return build_success_envelope(data, request.state.request_id)


@router.delete("/me/cccd")
async def delete_my_cccd_vault(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    data = await WorkerDossierService.delete_my_cccd(db, user)
    return build_success_envelope(data, request.state.request_id)


@router.post("/me/export-pdf")
async def export_my_worker_dossier_pdf(
    payload: ExportWorkerPdfRequest,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Response:
    user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
    pdf_bytes = await WorkerDossierService.export_my_legal_pdf(db, user, payload)
    filename = f"HoSoXinViec_CareerOS_{date.today().strftime('%Y%m%d')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
