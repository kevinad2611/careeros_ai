import asyncio
import datetime as dt
import logging
from zoneinfo import ZoneInfo

from app.core.celery_app import celery_app
from app.core.database import async_session_factory
from app.modules.admin.backup_schemas import PruneBackupsRequest, RunBackupRequest
from app.modules.admin.backup_service import DatabaseBackupService

logger = logging.getLogger(__name__)


async def _execute_scheduled_backup_async() -> dict[str, object]:
    async with async_session_factory() as db:
        policy, _ = await DatabaseBackupService.get_policy(db)
        if not policy.enabled:
            return {"status": "skipped", "reason": "backup_policy_disabled"}

        try:
            tz = ZoneInfo(policy.timezone)
        except Exception:
            tz = dt.UTC
        local_now = dt.datetime.now(tz)
        month_key = local_now.strftime("%Y-%m")

        overview = await DatabaseBackupService.get_overview(db)
        month_bucket = next((b for b in overview.months if b.month_key == month_key), None)
        has_master = bool(month_bucket and month_bucket.masters)

        created: list[str] = []
        if local_now.day == policy.master_day_of_month or not has_master:
            master = await DatabaseBackupService.run_backup(
                db,
                payload=RunBackupRequest(
                    backup_type="master",
                    reason=(
                        f"Scheduled monthly master backup ({policy.backup_time} {policy.timezone})"
                    ),
                ),
                actor_id=None,
            )
            created.append(master.backup_id)

        if local_now.day != policy.master_day_of_month:
            daily = await DatabaseBackupService.run_backup(
                db,
                payload=RunBackupRequest(
                    backup_type="daily",
                    reason=(
                        f"Scheduled daily delta backup ({policy.backup_time} {policy.timezone})"
                    ),
                ),
                actor_id=None,
            )
            created.append(daily.backup_id)

        pruned_months: list[str] = []
        if policy.auto_prune_enabled:
            prune_res = await DatabaseBackupService.prune_old_backups(
                db,
                payload=PruneBackupsRequest(
                    retention_months=policy.retention_months,
                    reason="Scheduled 2-month rolling retention prune",
                ),
                actor_id=None,
            )
            pruned_months = prune_res.deleted_months

        logger.info(
            "Scheduled DB backup completed: created=%s pruned_months=%s",
            created,
            pruned_months,
        )
        return {
            "status": "completed",
            "month_key": month_key,
            "created": created,
            "pruned_months": pruned_months,
        }


@celery_app.task(name="admin.run_scheduled_database_backup")
def run_scheduled_database_backup() -> dict[str, object]:
    """Nightly 23:55 VN schedule: Day 1 Master, Days 2..31 Daily Delta + 2-month prune."""
    return asyncio.run(_execute_scheduled_backup_async())
