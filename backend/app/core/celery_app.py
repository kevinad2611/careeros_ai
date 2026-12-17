from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "careeros_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.modules.admin.backup_tasks",
        "app.modules.i18n.tasks",
        "app.modules.portfolio.tasks",
        "app.modules.subscription.tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Ho_Chi_Minh",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    broker_connection_retry=False,
    broker_connection_max_retries=0,
    broker_connection_retry_on_startup=False,
    broker_transport_options={
        "socket_connect_timeout": 1,
        "socket_timeout": 1,
        "max_connections": 10,
    },
    beat_schedule={
        "nightly-database-backup-2355-vn": {
            "task": "admin.run_scheduled_database_backup",
            "schedule": crontab(hour=23, minute=55),
        },
    },
)
