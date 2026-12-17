from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

BackupType = Literal["master", "daily"]
RestoreMode = Literal["verify_isolated", "live_replace"]
StorageMode = Literal["local_vault", "local_plus_r2"]


class BackupPolicyConfig(BaseModel):
    enabled: bool = True
    master_day_of_month: int = Field(default=1, ge=1, le=28)
    backup_time: str = Field(default="23:55", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    timezone: str = Field(default="Asia/Ho_Chi_Minh", max_length=64)
    retention_months: int = Field(default=2, ge=1, le=12)
    auto_prune_enabled: bool = True
    storage_mode: StorageMode = "local_plus_r2"
    encryption_algorithm: str = "AES-256-GCM"


class BackupPolicyUpdateRequest(BaseModel):
    enabled: bool = True
    master_day_of_month: int = Field(default=1, ge=1, le=28)
    backup_time: str = Field(default="23:55", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    timezone: str = Field(default="Asia/Ho_Chi_Minh", max_length=64)
    retention_months: int = Field(default=2, ge=1, le=12)
    auto_prune_enabled: bool = True
    storage_mode: StorageMode = "local_plus_r2"
    reason: str = Field(default="Update database backup policy", min_length=3, max_length=255)


class BackupArtifactSummary(BaseModel):
    backup_id: str
    backup_type: BackupType
    month_key: str
    filename: str
    relative_path: str
    created_at_utc: datetime
    size_bytes: int
    sha256: str
    encrypted: bool
    encryption_algorithm: str
    alembic_revision: str | None = None
    table_count: int = 0
    row_count: int = 0
    parent_backup_id: str | None = None
    master_backup_id: str | None = None
    base_cutoff_utc: datetime | None = None
    affected_tables: list[str] = Field(default_factory=list)
    r2_synced: bool = False


class BackupMonthBucket(BaseModel):
    month_key: str
    is_retained: bool
    master_count: int
    daily_count: int
    total_size_bytes: int
    masters: list[BackupArtifactSummary]
    dailies: list[BackupArtifactSummary]


class StorageRecommendation(BaseModel):
    tier: str
    title_vi: str
    title_en: str
    location: str
    security_controls: list[str]
    status: Literal["active", "ready", "recommended_for_prod"]


class BackupOverviewResponse(BaseModel):
    policy: BackupPolicyConfig
    policy_version: int
    vault_root_display: str
    encryption_key_configured: bool
    r2_offsite_configured: bool
    current_month_key: str
    retained_months: list[str]
    total_archives: int
    total_size_bytes: int
    latest_master: BackupArtifactSummary | None = None
    latest_daily: BackupArtifactSummary | None = None
    months: list[BackupMonthBucket]
    storage_recommendations: list[StorageRecommendation]


class RunBackupRequest(BaseModel):
    backup_type: BackupType
    month_key_override: str | None = Field(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    reason: str = Field(default="Manual backup from Control Panel", min_length=3, max_length=255)


class PruneBackupsRequest(BaseModel):
    retention_months: int | None = Field(default=None, ge=1, le=12)
    reason: str = Field(
        default="Prune backups older than retention window", min_length=3, max_length=255
    )


class PruneBackupsResponse(BaseModel):
    retained_months: list[str]
    deleted_months: list[str]
    deleted_files_count: int
    freed_bytes: int


class RestoreStepLog(BaseModel):
    step_number: int
    stage: Literal["verify", "master", "daily_delta", "post_check"]
    backup_id: str | None = None
    status: Literal["passed", "failed"]
    duration_ms: int
    tables_processed: int = 0
    rows_applied: int = 0
    detail: str


class RestoreRequest(BaseModel):
    month_key: str = Field(..., pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    master_backup_id: str = Field(..., min_length=4, max_length=128)
    target_daily_backup_id: str | None = Field(default=None, max_length=128)
    mode: RestoreMode = "verify_isolated"
    confirmation_phrase: str | None = None
    reason: str = Field(default="Step-by-step restore verification", min_length=3, max_length=255)


class RestoreResponse(BaseModel):
    mode: RestoreMode
    status: Literal["passed", "failed"]
    month_key: str
    master_backup_id: str
    applied_daily_ids: list[str]
    total_duration_ms: int
    rto_seconds: float
    verified_tables: int
    verified_rows: int
    pre_restore_backup_id: str | None = None
    steps: list[RestoreStepLog]
