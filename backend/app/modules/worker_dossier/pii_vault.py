"""Per-User AES-256-GCM Encrypted CCCD/ID Vault (Option A — PDPL 2026 Compliant).

Security invariants:
- Plaintext CCCD/CMND is NEVER stored in PostgreSQL, NEVER logged, and NEVER exposed to recruiters.
- Stored in isolated per-user files (`cccd_<user_hex>.enc`) under `backend/var/pii_cccd_vault/`.
- Encrypted with AES-256-GCM using a random 96-bit nonce and AAD bound to `user_id`
  (`careeros:pii_cccd:<user_id>`), preventing cross-user file swaps.
- Decrypted ONLY in memory when the authenticated owner exports their own legal PDF dossier.
"""

import base64
import contextlib
import json
import os
import re
import stat
import uuid
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from app.core.config import Settings, get_settings

_BACKEND_ROOT = Path(__file__).resolve().parents[3]
_CCCD_RE = re.compile(r"^\d{9,12}$")


def validate_cccd_number(raw_cccd: str) -> str:
    cleaned = re.sub(r"[\s-]", "", raw_cccd.strip())
    if not _CCCD_RE.match(cleaned):
        raise ValueError("Số CCCD/CMND phải gồm từ 9 đến 12 chữ số.")
    return cleaned


def mask_cccd(raw_cccd: str | None) -> str | None:
    cleaned = (raw_cccd or "").strip()
    if not cleaned:
        return None
    if len(cleaned) <= 6:
        return "•" * len(cleaned)
    return f"{cleaned[:3]}{'•' * (len(cleaned) - 6)}{cleaned[-3:]}"


class UserCCCDVault:
    """Isolated AES-256-GCM vault for optional owner-only CCCD storage."""

    @staticmethod
    def _resolve_vault_dir(settings: Settings | None = None) -> Path:
        cfg = settings or get_settings()
        base_dir = (
            Path(cfg.ai_user_vault_dir).parent / "pii_cccd_vault"
            if (cfg.ai_user_vault_dir or "").strip()
            else (_BACKEND_ROOT / "var" / "pii_cccd_vault")
        )
        base_dir.mkdir(parents=True, exist_ok=True)
        with contextlib.suppress(OSError):
            os.chmod(base_dir, stat.S_IRWXU)
        return base_dir

    @staticmethod
    def _derive_aes_key(settings: Settings | None = None) -> bytes:
        cfg = settings or get_settings()
        material = (
            cfg.ai_config_encryption_key.strip()
            or cfg.backup_encryption_key.strip()
            or cfg.supabase_jwt_secret.strip()
        )
        if not material:
            raise RuntimeError("Missing server encryption key material for UserCCCDVault.")
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"careeros-pii-cccd-vault-v1",
            info=b"aes-256-gcm-user-cccd",
        )
        return hkdf.derive(material.encode("utf-8"))

    @staticmethod
    def _aad_for_user(user_id: uuid.UUID) -> bytes:
        return f"careeros:pii_cccd:{user_id}".encode()

    @staticmethod
    def vault_file_name(user_id: uuid.UUID) -> str:
        return f"cccd_{user_id.hex}.enc"

    @classmethod
    def write_cccd(
        cls,
        *,
        user_id: uuid.UUID,
        cccd_number: str,
        settings: Settings | None = None,
    ) -> tuple[str, str]:
        cleaned = validate_cccd_number(cccd_number)
        vault_dir = cls._resolve_vault_dir(settings)
        file_name = cls.vault_file_name(user_id)
        target_path = vault_dir / file_name
        tmp_path = vault_dir / f".{file_name}.{os.getpid()}.tmp"

        aes_key = cls._derive_aes_key(settings)
        nonce = os.urandom(12)
        payload = json.dumps(
            {"user_id": str(user_id), "cccd": cleaned},
            separators=(",", ":"),
        ).encode("utf-8")
        ct = AESGCM(aes_key).encrypt(nonce, payload, cls._aad_for_user(user_id))
        envelope = json.dumps(
            {
                "v": 1,
                "alg": "AES-256-GCM",
                "nonce": base64.b64encode(nonce).decode("ascii"),
                "ct": base64.b64encode(ct).decode("ascii"),
            },
            separators=(",", ":"),
        )
        tmp_path.write_text(envelope, encoding="utf-8")
        with contextlib.suppress(OSError):
            os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
        os.replace(tmp_path, target_path)
        return file_name, (mask_cccd(cleaned) or "••••••••••••")

    @classmethod
    def read_cccd(
        cls,
        *,
        user_id: uuid.UUID,
        vault_file_name: str | None = None,
        settings: Settings | None = None,
    ) -> str | None:
        expected_name = cls.vault_file_name(user_id)
        if vault_file_name and vault_file_name != expected_name:
            return None
        target_path = cls._resolve_vault_dir(settings) / expected_name
        if not target_path.exists():
            return None
        try:
            envelope = json.loads(target_path.read_text(encoding="utf-8"))
            nonce = base64.b64decode(envelope["nonce"])
            ct = base64.b64decode(envelope["ct"])
            raw = AESGCM(cls._derive_aes_key(settings)).decrypt(
                nonce, ct, cls._aad_for_user(user_id)
            )
            data = json.loads(raw.decode("utf-8"))
            if data.get("user_id") != str(user_id):
                return None
            return str(data.get("cccd") or "") or None
        except Exception:
            return None

    @classmethod
    def delete_cccd(
        cls,
        *,
        user_id: uuid.UUID,
        settings: Settings | None = None,
    ) -> bool:
        target_path = cls._resolve_vault_dir(settings) / cls.vault_file_name(user_id)
        if not target_path.exists():
            return False
        with contextlib.suppress(OSError):
            target_path.unlink()
        return not target_path.exists()
