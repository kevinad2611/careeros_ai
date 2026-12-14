import asyncio
import uuid

from app.core.celery_app import celery_app
from app.core.database import async_session_factory
from app.modules.i18n.service import BilingualContentService


async def _run_translation_job(job_id: str, protected_terms: list[str] | None) -> str:
    async with async_session_factory() as db:
        res = await BilingualContentService.process_translation_job(
            db,
            job_id=uuid.UUID(job_id),
            protected_terms=protected_terms,
        )
        return res.status


@celery_app.task(
    name="i18n.translate_content_job",
    bind=True,
    max_retries=3,
    default_retry_delay=15,
)
def translate_content_job_task(
    self,  # type: ignore[no-untyped-def]
    job_id: str,
    protected_terms: list[str] | None = None,
) -> dict[str, str]:
    """Async Celery worker task for vi -> en translation (CR-CP-002)."""
    job_status = asyncio.run(_run_translation_job(job_id, protected_terms))
    if job_status == "pending":
        raise self.retry(countdown=15 * (self.request.retries + 1))
    return {"job_id": job_id, "status": job_status}
