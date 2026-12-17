import datetime as dt
import hashlib
from pathlib import Path

import pytest
from cryptography.exceptions import InvalidTag

from app.core.celery_app import celery_app
from app.core.config import Settings
from app.modules.admin.backup_schemas import PruneBackupsRequest
from app.modules.admin.backup_service import (
    DatabaseBackupService,
    compute_retained_months,
    decrypt_bytes,
    encrypt_bytes,
)


def test_backup_aes256_gcm_roundtrip_and_tamper_detection() -> None:
    key = hashlib.sha256(b"unit-test-backup-key").digest()
    plaintext = b'{"tables":{"users":[]}}'
    encrypted = encrypt_bytes(plaintext, key)
    assert encrypted.startswith(b"COSBK1")
    assert decrypt_bytes(encrypted, key) == plaintext

    # Flip 1 byte in ciphertext -> AES-GCM authentication tag must reject
    tampered = bytearray(encrypted)
    tampered[-1] ^= 0xFF
    with pytest.raises((InvalidTag, ValueError)):
        decrypt_bytes(bytes(tampered), key)


def test_compute_retained_months_two_consecutive_and_year_boundary() -> None:
    dec = dt.datetime(2026, 12, 17, 16, 55, tzinfo=dt.UTC)
    assert compute_retained_months(dec, retention_months=2, tz_name="Asia/Ho_Chi_Minh") == [
        "2026-12",
        "2026-11",
    ]
    jan = dt.datetime(2027, 1, 5, 10, 0, tzinfo=dt.UTC)
    assert compute_retained_months(jan, retention_months=2, tz_name="Asia/Ho_Chi_Minh") == [
        "2027-01",
        "2026-12",
    ]


def test_celery_beat_nightly_2355_schedule_registered() -> None:
    schedule = celery_app.conf.beat_schedule
    assert "nightly-database-backup-2355-vn" in schedule
    entry = schedule["nightly-database-backup-2355-vn"]
    assert entry["task"] == "admin.run_scheduled_database_backup"
    assert entry["schedule"].hour == {23}
    assert entry["schedule"].minute == {55}
    assert celery_app.conf.timezone == "Asia/Ho_Chi_Minh"


@pytest.mark.asyncio
async def test_prune_old_backups_keeps_two_months_and_deletes_older(tmp_path: Path) -> None:
    # Create 3 monthly buckets: current, previous, and expired (2024-01)
    now = dt.datetime.now(dt.UTC)
    retained = compute_retained_months(now, retention_months=2)
    for m in [*retained, "2024-01", "2024-02"]:
        d = tmp_path / m / "master"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"master_{m}-01_235500.snapshot.json.gz.enc").write_bytes(b"x" * 128)

    class _DummyScalars:
        def scalar_one_or_none(self):
            return None

    class _DummySession:
        async def execute(self, *_args, **_kwargs):
            return _DummyScalars()

        def add(self, _obj):
            return None

        async def commit(self):
            return None

    cfg = Settings(backup_vault_dir=str(tmp_path))
    res = await DatabaseBackupService.prune_old_backups(
        _DummySession(),  # type: ignore[arg-type]
        payload=PruneBackupsRequest(retention_months=2, reason="unit test prune"),
        actor_id=None,
        settings=cfg,
    )
    assert res.deleted_months == ["2024-01", "2024-02"]
    assert res.deleted_files_count == 2
    assert res.freed_bytes == 256
    for m in retained:
        assert (tmp_path / m).exists()
    assert not (tmp_path / "2024-01").exists()
    assert not (tmp_path / "2024-02").exists()
