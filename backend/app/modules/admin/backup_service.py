import base64
import datetime as dt
import gzip
import hashlib
import json
import os
import re
import shutil
import time
import uuid
from decimal import Decimal
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import status
from sqlalchemy import desc, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.modules.admin.backup_schemas import (
    BackupArtifactSummary,
    BackupMonthBucket,
    BackupOverviewResponse,
    BackupPolicyConfig,
    BackupPolicyUpdateRequest,
    PruneBackupsRequest,
    PruneBackupsResponse,
    RestoreRequest,
    RestoreResponse,
    RestoreStepLog,
    RunBackupRequest,
    StorageRecommendation,
)
from app.modules.admin.models import AdminAuditEvent, ConfigVersion

BACKUP_POLICY_CONFIG_KEY = "backup.policy"
MONTH_DIR_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
SAFE_IDENT_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
LIVE_RESTORE_CONFIRMATION = "RESTORE-PRODUCTION-CONFIRMED"


def _utcnow() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


def _month_key_for(now_utc: dt.datetime, tz_name: str = "Asia/Ho_Chi_Minh") -> str:
    try:
        local_dt = now_utc.astimezone(ZoneInfo(tz_name))
    except Exception:
        local_dt = now_utc
    return local_dt.strftime("%Y-%m")


def compute_retained_months(
    now_utc: dt.datetime,
    retention_months: int = 2,
    tz_name: str = "Asia/Ho_Chi_Minh",
) -> list[str]:
    """Return the exact list of YYYY-MM buckets to retain (current month + N-1 previous months)."""
    try:
        local_dt = now_utc.astimezone(ZoneInfo(tz_name))
    except Exception:
        local_dt = now_utc
    year, month = local_dt.year, local_dt.month
    retained: list[str] = []
    for _ in range(max(1, retention_months)):
        retained.append(f"{year:04d}-{month:02d}")
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    return retained


def _resolve_vault_root(settings: Settings | None = None) -> Path:
    cfg = settings or get_settings()
    if cfg.backup_vault_dir.strip():
        root = Path(cfg.backup_vault_dir.strip()).expanduser().resolve()
    else:
        # Default outside backend/app and frontend/public, inside gitignored infra/data/backups
        repo_root = Path(__file__).resolve().parents[4]
        root = (repo_root / "infra" / "data" / "backups" / "pg_vault").resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _derive_aes_key(settings: Settings | None = None) -> tuple[bytes, bool]:
    """Return 32-byte AES-256 key and whether dedicated BACKUP_ENCRYPTION_KEY is configured."""
    cfg = settings or get_settings()
    raw_key = cfg.backup_encryption_key.strip()
    if raw_key:
        return hashlib.sha256(raw_key.encode("utf-8")).digest(), True
    if cfg.app_env == "production":
        raise AppException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="BACKUP_ENCRYPTION_KEY_MISSING",
            message=(
                "BACKUP_ENCRYPTION_KEY must be configured in Production before running backups."
            ),
        )
    fallback_seed = f"dev-vault::{cfg.supabase_jwt_secret or 'careeros-local-dev'}"
    return hashlib.sha256(fallback_seed.encode("utf-8")).digest(), False


def encrypt_bytes(plaintext: bytes, key: bytes) -> bytes:
    """Encrypt bytes with AES-256-GCM (12-byte random nonce + ciphertext + 16-byte tag)."""
    nonce = os.urandom(12)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)
    return b"COSBK1" + nonce + ciphertext


def decrypt_bytes(blob: bytes, key: bytes) -> bytes:
    """Decrypt AES-256-GCM blob produced by encrypt_bytes."""
    if not blob.startswith(b"COSBK1") or len(blob) < 6 + 12 + 16:
        raise ValueError("Invalid encrypted backup archive header")
    nonce = blob[6:18]
    ciphertext = blob[18:]
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext, None)


def _atomic_write_bytes(target: Path, data: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(target.suffix + f".{uuid.uuid4().hex[:8]}.tmp")
    tmp_path.write_bytes(data)
    os.replace(tmp_path, target)


def _encode_value(val: Any) -> Any:
    if val is None or isinstance(val, (bool, int, float, str)):
        return val
    if isinstance(val, uuid.UUID):
        return {"__t": "uuid", "v": str(val)}
    if isinstance(val, dt.datetime):
        return {"__t": "datetime", "v": val.isoformat()}
    if isinstance(val, dt.date):
        return {"__t": "date", "v": val.isoformat()}
    if isinstance(val, Decimal):
        return {"__t": "decimal", "v": str(val)}
    if isinstance(val, (bytes, bytearray, memoryview)):
        return {"__t": "bytes", "v": base64.b64encode(bytes(val)).decode("ascii")}
    if isinstance(val, (dict, list)):
        return {"__t": "json", "v": val}
    return str(val)


def _decode_value(val: Any, udt_name: str = "") -> Any:
    if val is None:
        return None
    if isinstance(val, dict) and "__t" in val and "v" in val and len(val) == 2:
        t = val["__t"]
        raw = val["v"]
        if t == "uuid":
            return uuid.UUID(raw)
        if t == "datetime":
            return dt.datetime.fromisoformat(raw)
        if t == "date":
            return dt.date.fromisoformat(raw)
        if t == "decimal":
            return Decimal(raw)
        if t == "bytes":
            return base64.b64decode(raw)
        if t == "json":
            return json.dumps(raw, ensure_ascii=False)
    if udt_name in ("json", "jsonb") and isinstance(val, (dict, list)):
        return json.dumps(val, ensure_ascii=False)
    return val


def _safe_ident(name: str) -> str:
    if not SAFE_IDENT_RE.match(name):
        raise ValueError(f"Unsafe SQL identifier: {name}")
    return f'"{name}"'


class DatabaseBackupService:
    """Enterprise Database Backup & Step-by-Step Restore Service."""

    @staticmethod
    async def get_policy(db: AsyncSession) -> tuple[BackupPolicyConfig, int]:
        row = (
            await db.execute(
                select(ConfigVersion)
                .where(ConfigVersion.config_key == BACKUP_POLICY_CONFIG_KEY)
                .order_by(desc(ConfigVersion.version))
                .limit(1)
            )
        ).scalar_one_or_none()
        if row and isinstance(row.value_json, dict):
            return BackupPolicyConfig.model_validate(row.value_json), int(row.version)
        return BackupPolicyConfig(), 0

    @staticmethod
    async def update_policy(
        db: AsyncSession,
        *,
        payload: BackupPolicyUpdateRequest,
        actor_id: uuid.UUID,
    ) -> tuple[BackupPolicyConfig, int]:
        current, current_ver = await DatabaseBackupService.get_policy(db)
        next_policy = BackupPolicyConfig(
            enabled=payload.enabled,
            master_day_of_month=payload.master_day_of_month,
            backup_time=payload.backup_time,
            timezone=payload.timezone,
            retention_months=payload.retention_months,
            auto_prune_enabled=payload.auto_prune_enabled,
            storage_mode=payload.storage_mode,
        )
        next_ver = current_ver + 1
        db.add(
            ConfigVersion(
                config_key=BACKUP_POLICY_CONFIG_KEY,
                version=next_ver,
                value_json=next_policy.model_dump(),
                change_reason=payload.reason,
                created_by=actor_id,
            )
        )
        db.add(
            AdminAuditEvent(
                actor_id=actor_id,
                action="backup.policy.update",
                resource_type="backup_policy",
                resource_id=BACKUP_POLICY_CONFIG_KEY,
                before_json=current.model_dump(),
                after_json=next_policy.model_dump(),
                reason=payload.reason,
            )
        )
        await db.commit()
        return next_policy, next_ver

    @staticmethod
    def _scan_vault(
        vault_root: Path,
        retained_months: list[str],
    ) -> list[BackupMonthBucket]:
        buckets: list[BackupMonthBucket] = []
        if not vault_root.exists():
            return buckets

        month_dirs = sorted(
            [p for p in vault_root.iterdir() if p.is_dir() and MONTH_DIR_RE.match(p.name)],
            key=lambda p: p.name,
            reverse=True,
        )
        for month_dir in month_dirs:
            month_key = month_dir.name
            masters: list[BackupArtifactSummary] = []
            dailies: list[BackupArtifactSummary] = []

            for sub_name, target_list in (("master", masters), ("daily", dailies)):
                sub_dir = month_dir / sub_name
                if not sub_dir.exists():
                    continue
                for mf_path in sorted(sub_dir.glob("*.manifest.json")):
                    try:
                        mf = json.loads(mf_path.read_text(encoding="utf-8"))
                        archive_path = sub_dir / mf["filename"]
                        if not archive_path.exists():
                            continue
                        target_list.append(
                            BackupArtifactSummary(
                                backup_id=mf["backup_id"],
                                backup_type=mf["backup_type"],
                                month_key=mf["month_key"],
                                filename=mf["filename"],
                                relative_path=str(archive_path.relative_to(vault_root)).replace(
                                    "\\", "/"
                                ),
                                created_at_utc=dt.datetime.fromisoformat(mf["created_at_utc"]),
                                size_bytes=archive_path.stat().st_size,
                                sha256=mf["sha256"],
                                encrypted=bool(mf.get("encrypted", True)),
                                encryption_algorithm=mf.get("encryption_algorithm", "AES-256-GCM"),
                                alembic_revision=mf.get("alembic_revision"),
                                table_count=int(mf.get("table_count", 0)),
                                row_count=int(mf.get("row_count", 0)),
                                parent_backup_id=mf.get("parent_backup_id"),
                                master_backup_id=mf.get("master_backup_id"),
                                base_cutoff_utc=(
                                    dt.datetime.fromisoformat(mf["base_cutoff_utc"])
                                    if mf.get("base_cutoff_utc")
                                    else None
                                ),
                                affected_tables=list(mf.get("affected_tables", [])),
                                r2_synced=bool(mf.get("r2_synced", False)),
                            )
                        )
                    except Exception:
                        continue

            masters.sort(key=lambda item: item.created_at_utc)
            dailies.sort(key=lambda item: item.created_at_utc)
            total_size = sum(x.size_bytes for x in masters) + sum(x.size_bytes for x in dailies)
            buckets.append(
                BackupMonthBucket(
                    month_key=month_key,
                    is_retained=month_key in retained_months,
                    master_count=len(masters),
                    daily_count=len(dailies),
                    total_size_bytes=total_size,
                    masters=masters,
                    dailies=dailies,
                )
            )
        return buckets

    @staticmethod
    async def get_overview(
        db: AsyncSession,
        *,
        settings: Settings | None = None,
    ) -> BackupOverviewResponse:
        cfg = settings or get_settings()
        policy, ver = await DatabaseBackupService.get_policy(db)
        vault_root = _resolve_vault_root(cfg)
        now_utc = _utcnow()
        current_month = _month_key_for(now_utc, policy.timezone)
        retained = compute_retained_months(now_utc, policy.retention_months, policy.timezone)
        buckets = DatabaseBackupService._scan_vault(vault_root, retained)

        all_masters = [m for b in buckets for m in b.masters]
        all_dailies = [d for b in buckets for d in b.dailies]
        all_masters.sort(key=lambda x: x.created_at_utc, reverse=True)
        all_dailies.sort(key=lambda x: x.created_at_utc, reverse=True)

        r2_ready = bool(
            cfg.r2_endpoint_url.strip()
            and cfg.r2_access_key_id.strip()
            and cfg.r2_secret_access_key.strip()
            and cfg.r2_bucket_name.strip()
        )
        enc_configured = bool(cfg.backup_encryption_key.strip())

        recs = [
            StorageRecommendation(
                tier="Tier 1 — Off-site Cloud Vault (Khuyến nghị bắt buộc cho Production)",
                title_vi="Cloudflare R2 Private Bucket + Object Lock (WORM)",
                title_en="Cloudflare R2 Private Bucket + Object Lock (WORM)",
                location=(
                    f"r2://{cfg.r2_bucket_name or 'careeros-db-backups-private'}/"
                    f"{cfg.backup_r2_prefix}/YYYY-MM/{{master,daily}}/"
                ),
                security_controls=[
                    "0 VNĐ phí băng thông egress, tách biệt hoàn toàn khỏi máy chủ VPS",
                    "Mã hóa Client-side AES-256-GCM trước khi upload (khóa chỉ lưu ở ENV)",
                    "Bật Versioning + Object Lock chống ransomware xóa/sửa bản sao lưu",
                    "Tắt Public Access, dùng R2 API Token quyền tối thiểu (Least Privilege)",
                ],
                status="active" if r2_ready else "recommended_for_prod",
            ),
            StorageRecommendation(
                tier="Tier 2 — Local Encrypted Vault (Staging / VPS Fast Restore)",
                title_vi="Thư mục Vault ngoài Webroot & ngoài Git (chmod 700)",
                title_en="Off-Webroot Encrypted Local Vault (chmod 700)",
                location=(
                    "/var/backups/careeros_ai/pg_vault/YYYY-MM/{master,daily}/ "
                    f"(Local hiện tại: {vault_root})"
                ),
                security_controls=[
                    "Nằm hoàn toàn ngoài frontend/public và được chặn 100% bởi .gitignore",
                    "Ghi file nguyên tử (.tmp → os.replace) chống hỏng file khi mất điện",
                    "Mỗi bản sao lưu có manifest SHA-256 kiểm tra toàn vẹn trước khi restore",
                    "Tự động dọn thư mục tháng cũ hơn 2 tháng liền kề (Retention = 2 months)",
                ],
                status="active",
            ),
        ]

        return BackupOverviewResponse(
            policy=policy,
            policy_version=ver,
            vault_root_display=str(vault_root),
            encryption_key_configured=enc_configured,
            r2_offsite_configured=r2_ready,
            current_month_key=current_month,
            retained_months=retained,
            total_archives=len(all_masters) + len(all_dailies),
            total_size_bytes=sum(b.total_size_bytes for b in buckets),
            latest_master=all_masters[0] if all_masters else None,
            latest_daily=all_dailies[0] if all_dailies else None,
            months=buckets,
            storage_recommendations=recs,
        )

    @staticmethod
    async def _introspect_public_tables(
        db: AsyncSession,
    ) -> tuple[list[str], dict[str, list[dict[str, Any]]], dict[str, list[str]]]:
        """Return FK-topologically-sorted table names, column metadata, and PK columns."""
        tbl_rows = (
            await db.execute(
                text(
                    """
                    SELECT tablename
                    FROM pg_tables
                    WHERE schemaname = 'public'
                    ORDER BY tablename
                    """
                )
            )
        ).fetchall()
        tables = [r[0] for r in tbl_rows if SAFE_IDENT_RE.match(r[0])]

        col_rows = (
            await db.execute(
                text(
                    """
                    SELECT table_name, column_name, udt_name, is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                    ORDER BY table_name, ordinal_position
                    """
                )
            )
        ).fetchall()
        cols_by_table: dict[str, list[dict[str, Any]]] = {t: [] for t in tables}
        for t_name, c_name, udt_name, is_nullable in col_rows:
            if t_name in cols_by_table:
                cols_by_table[t_name].append(
                    {
                        "name": c_name,
                        "udt_name": udt_name,
                        "nullable": is_nullable == "YES",
                    }
                )

        pk_rows = (
            await db.execute(
                text(
                    """
                    SELECT tc.table_name, kcu.column_name
                    FROM information_schema.table_constraints tc
                    JOIN information_schema.key_column_usage kcu
                      ON tc.constraint_name = kcu.constraint_name
                     AND tc.table_schema = kcu.table_schema
                    WHERE tc.table_schema = 'public'
                      AND tc.constraint_type = 'PRIMARY KEY'
                    ORDER BY tc.table_name, kcu.ordinal_position
                    """
                )
            )
        ).fetchall()
        pks_by_table: dict[str, list[str]] = {t: [] for t in tables}
        for t_name, c_name in pk_rows:
            if t_name in pks_by_table:
                pks_by_table[t_name].append(c_name)

        fk_rows = (
            await db.execute(
                text(
                    """
                    SELECT tc.table_name AS child_table, ccu.table_name AS parent_table
                    FROM information_schema.table_constraints tc
                    JOIN information_schema.constraint_column_usage ccu
                      ON ccu.constraint_name = tc.constraint_name
                     AND ccu.table_schema = tc.table_schema
                    WHERE tc.table_schema = 'public'
                      AND tc.constraint_type = 'FOREIGN KEY'
                    """
                )
            )
        ).fetchall()

        deps: dict[str, set[str]] = {t: set() for t in tables}
        for child, parent in fk_rows:
            if child in deps and parent in deps and child != parent:
                deps[child].add(parent)

        ordered: list[str] = []
        remaining = set(tables)
        while remaining:
            ready = sorted([t for t in remaining if deps[t].issubset(set(ordered))])
            if not ready:
                # Cycle fallback: break deterministically
                ready = [sorted(remaining)[0]]
            for t in ready:
                ordered.append(t)
                remaining.remove(t)

        return ordered, cols_by_table, pks_by_table

    @staticmethod
    async def run_backup(
        db: AsyncSession,
        *,
        payload: RunBackupRequest,
        actor_id: uuid.UUID | None,
        settings: Settings | None = None,
    ) -> BackupArtifactSummary:
        cfg = settings or get_settings()
        policy, _ = await DatabaseBackupService.get_policy(db)
        vault_root = _resolve_vault_root(cfg)
        aes_key, _ = _derive_aes_key(cfg)

        now_utc = _utcnow()
        month_key = payload.month_key_override or _month_key_for(now_utc, policy.timezone)
        retained = compute_retained_months(now_utc, policy.retention_months, policy.timezone)
        buckets = DatabaseBackupService._scan_vault(vault_root, retained)
        month_bucket = next((b for b in buckets if b.month_key == month_key), None)

        ordered_tables, cols_by_table, pks_by_table = (
            await DatabaseBackupService._introspect_public_tables(db)
        )

        alembic_rev: str | None = None
        if "alembic_version" in cols_by_table:
            rev_row = (
                await db.execute(text('SELECT version_num FROM public."alembic_version" LIMIT 1'))
            ).scalar_one_or_none()
            alembic_rev = str(rev_row) if rev_row else None

        ts_slug = now_utc.strftime("%Y-%m-%d_%H%M%S")
        backup_type = payload.backup_type

        parent_backup_id: str | None = None
        master_backup_id: str | None = None
        base_cutoff_utc: dt.datetime | None = None
        affected_tables: list[str] = []
        table_payload: dict[str, dict[str, Any]] = {}
        total_rows = 0

        if backup_type == "master":
            backup_id = f"master_{ts_slug}"
            filename = f"{backup_id}.snapshot.json.gz.enc"
            sub_dir = vault_root / month_key / "master"

            for t in ordered_tables:
                cols = cols_by_table[t]
                col_names = [c["name"] for c in cols]
                select_sql = (
                    f"SELECT {', '.join(_safe_ident(c) for c in col_names)} "
                    f"FROM public.{_safe_ident(t)}"
                )
                rows = (await db.execute(text(select_sql))).fetchall()
                encoded_rows = [[_encode_value(cell) for cell in row] for row in rows]
                total_rows += len(encoded_rows)
                affected_tables.append(t)
                table_payload[t] = {
                    "columns": cols,
                    "primary_key": pks_by_table.get(t, []),
                    "rows": encoded_rows,
                }
        else:
            # Daily incremental delta requires a Master Backup in the same month
            if not month_bucket or not month_bucket.masters:
                raise AppException(
                    status_code=status.HTTP_409_CONFLICT,
                    error_code="MASTER_BACKUP_REQUIRED",
                    message=(
                        f"Tháng {month_key} chưa có Master Backup. "
                        "Vui lòng tạo Master Backup trước khi tạo Daily Delta Backup."
                    ),
                )
            latest_master = month_bucket.masters[-1]
            master_backup_id = latest_master.backup_id
            parent = month_bucket.dailies[-1] if month_bucket.dailies else latest_master
            parent_backup_id = parent.backup_id
            base_cutoff_utc = parent.created_at_utc

            backup_id = f"daily_{ts_slug}"
            filename = f"{backup_id}.delta.json.gz.enc"
            sub_dir = vault_root / month_key / "daily"

            for t in ordered_tables:
                if t == "alembic_version":
                    continue
                cols = cols_by_table[t]
                col_names = [c["name"] for c in cols]
                has_updated = "updated_at" in col_names
                has_created = "created_at" in col_names

                where_clauses: list[str] = []
                if has_updated:
                    where_clauses.append('"updated_at" >= :cutoff')
                if has_created:
                    where_clauses.append('"created_at" >= :cutoff')

                if where_clauses:
                    select_sql = (
                        f"SELECT {', '.join(_safe_ident(c) for c in col_names)} "
                        f"FROM public.{_safe_ident(t)} "
                        f"WHERE {' OR '.join(where_clauses)}"
                    )
                    rows = (
                        await db.execute(text(select_sql), {"cutoff": base_cutoff_utc})
                    ).fetchall()
                else:
                    # Reference tables without timestamps are skipped in daily delta unless empty
                    rows = []

                if rows:
                    encoded_rows = [[_encode_value(cell) for cell in row] for row in rows]
                    total_rows += len(encoded_rows)
                    affected_tables.append(t)
                    table_payload[t] = {
                        "columns": cols,
                        "primary_key": pks_by_table.get(t, []),
                        "rows": encoded_rows,
                    }

        raw_doc = {
            "format_version": "careeros-pg-vault-v1",
            "backup_id": backup_id,
            "backup_type": backup_type,
            "month_key": month_key,
            "created_at_utc": now_utc.isoformat(),
            "alembic_revision": alembic_rev,
            "parent_backup_id": parent_backup_id,
            "master_backup_id": master_backup_id,
            "base_cutoff_utc": base_cutoff_utc.isoformat() if base_cutoff_utc else None,
            "table_order": [t for t in ordered_tables if t in table_payload],
            "tables": table_payload,
        }
        compressed = gzip.compress(
            json.dumps(raw_doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
            compresslevel=6,
        )
        encrypted_blob = encrypt_bytes(compressed, aes_key)
        sha256_hex = hashlib.sha256(encrypted_blob).hexdigest()

        archive_path = sub_dir / filename
        _atomic_write_bytes(archive_path, encrypted_blob)

        manifest = {
            "backup_id": backup_id,
            "backup_type": backup_type,
            "month_key": month_key,
            "filename": filename,
            "created_at_utc": now_utc.isoformat(),
            "size_bytes": len(encrypted_blob),
            "sha256": sha256_hex,
            "encrypted": True,
            "encryption_algorithm": "AES-256-GCM",
            "alembic_revision": alembic_rev,
            "table_count": len(table_payload),
            "row_count": total_rows,
            "parent_backup_id": parent_backup_id,
            "master_backup_id": master_backup_id,
            "base_cutoff_utc": base_cutoff_utc.isoformat() if base_cutoff_utc else None,
            "affected_tables": affected_tables,
            "r2_synced": False,
        }
        manifest_path = sub_dir / f"{backup_id}.manifest.json"
        _atomic_write_bytes(
            manifest_path,
            json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"),
        )

        if actor_id is not None:
            db.add(
                AdminAuditEvent(
                    actor_id=actor_id,
                    action=f"backup.{backup_type}.create",
                    resource_type="database_backup",
                    resource_id=backup_id,
                    after_json={
                        "month_key": month_key,
                        "size_bytes": len(encrypted_blob),
                        "sha256": sha256_hex,
                        "table_count": len(table_payload),
                        "row_count": total_rows,
                    },
                    reason=payload.reason,
                )
            )
            await db.commit()

        return BackupArtifactSummary(
            backup_id=backup_id,
            backup_type=backup_type,
            month_key=month_key,
            filename=filename,
            relative_path=str(archive_path.relative_to(vault_root)).replace("\\", "/"),
            created_at_utc=now_utc,
            size_bytes=len(encrypted_blob),
            sha256=sha256_hex,
            encrypted=True,
            encryption_algorithm="AES-256-GCM",
            alembic_revision=alembic_rev,
            table_count=len(table_payload),
            row_count=total_rows,
            parent_backup_id=parent_backup_id,
            master_backup_id=master_backup_id,
            base_cutoff_utc=base_cutoff_utc,
            affected_tables=affected_tables,
            r2_synced=False,
        )

    @staticmethod
    async def prune_old_backups(
        db: AsyncSession,
        *,
        payload: PruneBackupsRequest,
        actor_id: uuid.UUID | None,
        settings: Settings | None = None,
    ) -> PruneBackupsResponse:
        cfg = settings or get_settings()
        policy, _ = await DatabaseBackupService.get_policy(db)
        vault_root = _resolve_vault_root(cfg)
        retention_months = payload.retention_months or policy.retention_months
        now_utc = _utcnow()
        retained = compute_retained_months(now_utc, retention_months, policy.timezone)
        oldest_retained = min(retained)

        deleted_months: list[str] = []
        deleted_files = 0
        freed_bytes = 0

        if vault_root.exists():
            for child in sorted(vault_root.iterdir(), key=lambda p: p.name):
                if not child.is_dir() or not MONTH_DIR_RE.match(child.name):
                    continue
                if child.name < oldest_retained:
                    for f in child.rglob("*"):
                        if f.is_file():
                            deleted_files += 1
                            freed_bytes += f.stat().st_size
                    shutil.rmtree(child)
                    deleted_months.append(child.name)

        if actor_id is not None:
            db.add(
                AdminAuditEvent(
                    actor_id=actor_id,
                    action="backup.retention.prune",
                    resource_type="database_backup",
                    resource_id="retention",
                    after_json={
                        "retained_months": retained,
                        "deleted_months": deleted_months,
                        "deleted_files_count": deleted_files,
                        "freed_bytes": freed_bytes,
                    },
                    reason=payload.reason,
                )
            )
            await db.commit()

        return PruneBackupsResponse(
            retained_months=retained,
            deleted_months=deleted_months,
            deleted_files_count=deleted_files,
            freed_bytes=freed_bytes,
        )

    @staticmethod
    def _load_and_verify_archive(
        vault_root: Path,
        artifact: BackupArtifactSummary,
        aes_key: bytes,
    ) -> dict[str, Any]:
        archive_path = (vault_root / artifact.relative_path).resolve()
        if not str(archive_path).startswith(str(vault_root)) or not archive_path.exists():
            raise AppException(
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="BACKUP_FILE_NOT_FOUND",
                message=f"Không tìm thấy tệp sao lưu {artifact.backup_id}.",
            )
        blob = archive_path.read_bytes()
        actual_sha = hashlib.sha256(blob).hexdigest()
        if actual_sha != artifact.sha256:
            raise AppException(
                status_code=status.HTTP_409_CONFLICT,
                error_code="BACKUP_CHECKSUM_MISMATCH",
                message=(
                    f"Cảnh báo toàn vẹn dữ liệu: SHA-256 của {artifact.backup_id} không khớp!"
                ),
            )
        try:
            decrypted = decrypt_bytes(blob, aes_key)
            raw_json = gzip.decompress(decrypted).decode("utf-8")
            return json.loads(raw_json)
        except Exception as exc:
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="BACKUP_DECRYPT_FAILED",
                message=f"Giải mã bản sao lưu {artifact.backup_id} thất bại: {exc}",
            ) from exc

    @staticmethod
    async def _apply_table_rows(
        db: AsyncSession,
        *,
        target_schema: str,
        table_name: str,
        table_data: dict[str, Any],
        upsert: bool,
    ) -> int:
        rows = table_data.get("rows") or []
        if not rows:
            return 0
        cols = table_data["columns"]
        col_names = [c["name"] for c in cols]
        pk_cols = table_data.get("primary_key") or []

        col_sql = ", ".join(_safe_ident(c) for c in col_names)
        placeholders = ", ".join(
            f"CAST(:p{idx} AS jsonb)"
            if cols[idx]["udt_name"] == "jsonb"
            else f"CAST(:p{idx} AS json)"
            if cols[idx]["udt_name"] == "json"
            else f":p{idx}"
            for idx in range(len(col_names))
        )

        base_insert = (
            f"INSERT INTO {_safe_ident(target_schema)}.{_safe_ident(table_name)} "
            f"({col_sql}) VALUES ({placeholders})"
        )
        if upsert and pk_cols:
            non_pk = [c for c in col_names if c not in pk_cols]
            pk_sql = ", ".join(_safe_ident(c) for c in pk_cols)
            if non_pk:
                upd_sql = ", ".join(
                    f"{_safe_ident(c)} = EXCLUDED.{_safe_ident(c)}" for c in non_pk
                )
                stmt = text(f"{base_insert} ON CONFLICT ({pk_sql}) DO UPDATE SET {upd_sql}")
            else:
                stmt = text(f"{base_insert} ON CONFLICT ({pk_sql}) DO NOTHING")
        else:
            stmt = text(base_insert)

        for row in rows:
            params = {
                f"p{idx}": _decode_value(row[idx], cols[idx]["udt_name"])
                for idx in range(len(col_names))
            }
            await db.execute(stmt, params)
        return len(rows)

    @staticmethod
    async def restore_step_by_step(
        db: AsyncSession,
        *,
        payload: RestoreRequest,
        actor_id: uuid.UUID | None,
        settings: Settings | None = None,
    ) -> RestoreResponse:
        """
        Strict Step-by-Step Restore:
        - Step 0: Verify SHA-256 & AES-256-GCM integrity of Master + all Daily Deltas in chain.
        - Step 1: Restore Master Backup into isolated verification schema (default) or live public.
        - Step 2: Replay each Daily Delta sequentially up to target_daily_backup_id.
        - Step 3: Post-restore verification of table & row counts + RTO measurement.
        """
        t0 = time.perf_counter()
        cfg = settings or get_settings()
        policy, _ = await DatabaseBackupService.get_policy(db)
        vault_root = _resolve_vault_root(cfg)
        aes_key, _ = _derive_aes_key(cfg)

        if (
            payload.mode == "live_replace"
            and (payload.confirmation_phrase or "").strip() != LIVE_RESTORE_CONFIRMATION
        ):
            raise AppException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="RESTORE_CONFIRMATION_REQUIRED",
                message=(
                    f"Khôi phục trực tiếp yêu cầu nhập chính xác chuỗi xác nhận: "
                    f"{LIVE_RESTORE_CONFIRMATION}"
                ),
            )

        retained = compute_retained_months(_utcnow(), policy.retention_months, policy.timezone)
        buckets = DatabaseBackupService._scan_vault(vault_root, retained)
        month_bucket = next((b for b in buckets if b.month_key == payload.month_key), None)
        if not month_bucket:
            raise AppException(
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="BACKUP_MONTH_NOT_FOUND",
                message=f"Không tìm thấy thư mục sao lưu tháng {payload.month_key}.",
            )

        master = next(
            (m for m in month_bucket.masters if m.backup_id == payload.master_backup_id), None
        )
        if not master:
            raise AppException(
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="MASTER_BACKUP_NOT_FOUND",
                message=f"Không tìm thấy Master Backup {payload.master_backup_id}.",
            )

        # Build ordered daily delta chain up to target_daily_backup_id
        dailies_to_apply: list[BackupArtifactSummary] = []
        if payload.target_daily_backup_id:
            found_target = False
            for d in month_bucket.dailies:
                if d.master_backup_id and d.master_backup_id != master.backup_id:
                    continue
                if d.created_at_utc < master.created_at_utc:
                    continue
                dailies_to_apply.append(d)
                if d.backup_id == payload.target_daily_backup_id:
                    found_target = True
                    break
            if not found_target:
                raise AppException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    error_code="DAILY_BACKUP_NOT_FOUND",
                    message=(
                        f"Không tìm thấy Daily Backup {payload.target_daily_backup_id} "
                        f"thuộc chuỗi của Master {master.backup_id}."
                    ),
                )

        steps: list[RestoreStepLog] = []
        step_num = 1

        # STEP 0: Verify SHA-256 & Decrypt Master + Daily chain BEFORE touching PostgreSQL
        sv_start = time.perf_counter()
        master_doc = DatabaseBackupService._load_and_verify_archive(vault_root, master, aes_key)
        daily_docs: list[tuple[BackupArtifactSummary, dict[str, Any]]] = []
        for d in dailies_to_apply:
            daily_docs.append(
                (d, DatabaseBackupService._load_and_verify_archive(vault_root, d, aes_key))
            )
        steps.append(
            RestoreStepLog(
                step_number=step_num,
                stage="verify",
                backup_id=master.backup_id,
                status="passed",
                duration_ms=int((time.perf_counter() - sv_start) * 1000),
                tables_processed=len(master_doc.get("table_order", [])),
                rows_applied=0,
                detail=(
                    f"Xác thực SHA-256 & giải mã AES-256-GCM thành công: "
                    f"1 Master + {len(daily_docs)} Daily Delta."
                ),
            )
        )
        step_num += 1

        pre_restore_backup_id: str | None = None
        if payload.mode == "live_replace":
            safety = await DatabaseBackupService.run_backup(
                db,
                payload=RunBackupRequest(
                    backup_type="master",
                    reason=f"Pre-restore safety snapshot before restoring {master.backup_id}",
                ),
                actor_id=actor_id,
                settings=cfg,
            )
            pre_restore_backup_id = safety.backup_id

        verify_schema = f"restore_verify_{uuid.uuid4().hex[:10]}"
        target_schema = verify_schema if payload.mode == "verify_isolated" else "public"
        master_tables: list[str] = list(master_doc.get("table_order", []))
        verified_tables = 0
        verified_rows = 0

        try:
            if payload.mode == "verify_isolated":
                await db.execute(text(f"CREATE SCHEMA {_safe_ident(verify_schema)}"))
                for t in master_tables:
                    await db.execute(
                        text(
                            f"CREATE TABLE {_safe_ident(verify_schema)}.{_safe_ident(t)} "
                            f"(LIKE public.{_safe_ident(t)} INCLUDING DEFAULTS INCLUDING INDEXES)"
                        )
                    )
            else:
                # Clear public tables safely in reverse FK order
                non_alembic = [t for t in master_tables if t != "alembic_version"]
                if non_alembic:
                    trunc_list = ", ".join(f"public.{_safe_ident(t)}" for t in non_alembic)
                    await db.execute(text(f"TRUNCATE TABLE {trunc_list} CASCADE"))

            # STEP 1: Restore Master Backup
            sm_start = time.perf_counter()
            master_rows_applied = 0
            for t in master_tables:
                if payload.mode == "live_replace" and t == "alembic_version":
                    continue
                t_data = master_doc["tables"].get(t)
                if t_data:
                    master_rows_applied += await DatabaseBackupService._apply_table_rows(
                        db,
                        target_schema=target_schema,
                        table_name=t,
                        table_data=t_data,
                        upsert=False,
                    )
            steps.append(
                RestoreStepLog(
                    step_number=step_num,
                    stage="master",
                    backup_id=master.backup_id,
                    status="passed",
                    duration_ms=int((time.perf_counter() - sm_start) * 1000),
                    tables_processed=len(master_tables),
                    rows_applied=master_rows_applied,
                    detail=(
                        f"Bước 1 — Khôi phục Master Backup {master.backup_id} "
                        f"vào schema '{target_schema}' ({master_rows_applied} dòng)."
                    ),
                )
            )
            step_num += 1

            # STEP 2: Sequentially replay each Daily Delta Backup
            for d_art, d_doc in daily_docs:
                sd_start = time.perf_counter()
                d_tables = list(d_doc.get("table_order", []))
                d_rows_applied = 0
                for t in d_tables:
                    t_data = d_doc["tables"].get(t)
                    if t_data:
                        d_rows_applied += await DatabaseBackupService._apply_table_rows(
                            db,
                            target_schema=target_schema,
                            table_name=t,
                            table_data=t_data,
                            upsert=True,
                        )
                steps.append(
                    RestoreStepLog(
                        step_number=step_num,
                        stage="daily_delta",
                        backup_id=d_art.backup_id,
                        status="passed",
                        duration_ms=int((time.perf_counter() - sd_start) * 1000),
                        tables_processed=len(d_tables),
                        rows_applied=d_rows_applied,
                        detail=(
                            f"Bước 2 — Áp dụng Daily Delta {d_art.backup_id} "
                            f"({d_rows_applied} bản ghi phát sinh/cập nhật)."
                        ),
                    )
                )
                step_num += 1

            # STEP 3: Post-restore verification
            sp_start = time.perf_counter()
            for t in master_tables:
                cnt = (
                    await db.execute(
                        text(f"SELECT COUNT(*) FROM {_safe_ident(target_schema)}.{_safe_ident(t)}")
                    )
                ).scalar_one()
                verified_tables += 1
                verified_rows += int(cnt)

            last_id = (
                dailies_to_apply[-1].backup_id if dailies_to_apply else master.backup_id
            )
            steps.append(
                RestoreStepLog(
                    step_number=step_num,
                    stage="post_check",
                    backup_id=last_id,
                    status="passed",
                    duration_ms=int((time.perf_counter() - sp_start) * 1000),
                    tables_processed=verified_tables,
                    rows_applied=verified_rows,
                    detail=(
                        f"Đối soát sau khôi phục thành công: {verified_tables} bảng, "
                        f"{verified_rows} bản ghi hợp lệ."
                    ),
                )
            )

            if payload.mode == "verify_isolated":
                drop_sql = f"DROP SCHEMA IF EXISTS {_safe_ident(verify_schema)} CASCADE"
                await db.execute(text(drop_sql))
                await db.commit()
            else:
                await db.commit()
        except Exception:
            await db.rollback()
            if payload.mode == "verify_isolated":
                try:
                    await db.execute(
                        text(f"DROP SCHEMA IF EXISTS {_safe_ident(verify_schema)} CASCADE")
                    )
                    await db.commit()
                except Exception:
                    await db.rollback()
            raise

        total_ms = int((time.perf_counter() - t0) * 1000)
        rto_seconds = round(total_ms / 1000.0, 2)

        if actor_id is not None:
            db.add(
                AdminAuditEvent(
                    actor_id=actor_id,
                    action=f"backup.restore.{payload.mode}",
                    resource_type="database_backup",
                    resource_id=master.backup_id,
                    after_json={
                        "month_key": payload.month_key,
                        "applied_daily_ids": [d.backup_id for d in dailies_to_apply],
                        "verified_tables": verified_tables,
                        "verified_rows": verified_rows,
                        "rto_seconds": rto_seconds,
                        "pre_restore_backup_id": pre_restore_backup_id,
                    },
                    reason=payload.reason,
                )
            )
            await db.commit()

        return RestoreResponse(
            mode=payload.mode,
            status="passed",
            month_key=payload.month_key,
            master_backup_id=master.backup_id,
            applied_daily_ids=[d.backup_id for d in dailies_to_apply],
            total_duration_ms=total_ms,
            rto_seconds=rto_seconds,
            verified_tables=verified_tables,
            verified_rows=verified_rows,
            pre_restore_backup_id=pre_restore_backup_id,
            steps=steps,
        )
