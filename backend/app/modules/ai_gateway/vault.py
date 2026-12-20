"""Per-User AES-256-GCM Encrypted AI Agent Credential Vault.

Security invariants:
- Each user's BYOK secret is stored in an isolated encrypted file (`user_<uuid>.enc`).
- Encrypted with AES-256-GCM using a unique 96-bit random nonce per write and
  Additional Authenticated Data (AAD) cryptographically bound to `user_id`
  (prevents cross-user file swap / confused-deputy attacks).
- Master key is derived via HKDF-SHA256 from server-side environment secret
  (`AI_CONFIG_ENCRYPTION_KEY`, falling back to `BACKUP_ENCRYPTION_KEY` or `SUPABASE_JWT_SECRET`).
- File writes are atomic (`tmp` -> `os.replace`) with restrictive `0600` permissions on POSIX.
- Plaintext API keys are NEVER logged, NEVER stored in PostgreSQL, and NEVER returned to clients.
"""

import base64
import contextlib
import json
import os
import stat
import uuid
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from app.core.config import Settings, get_settings

_BACKEND_ROOT = Path(__file__).resolve().parents[3]


def mask_secret(raw_secret: str | None) -> str | None:
    """Return a non-reversible masked preview (e.g. 'sk-pr••••9a2f') safe for UI display."""
    cleaned = (raw_secret or "").strip()
    if not cleaned:
        return None
    if len(cleaned) <= 8:
        return "•" * len(cleaned)
    return f"{cleaned[:5]}••••{cleaned[-4:]}"


class UserAIVault:
    """Manages isolated AES-256-GCM encrypted credential files per user_id."""

    @staticmethod
    def _resolve_vault_dir(settings: Settings | None = None) -> Path:
        cfg = settings or get_settings()
        raw_dir = (cfg.ai_user_vault_dir or "").strip()
        vault_dir = Path(raw_dir) if raw_dir else (_BACKEND_ROOT / "var" / "ai_user_vault")
        vault_dir.mkdir(parents=True, exist_ok=True)
        with contextlib.suppress(OSError):
            os.chmod(vault_dir, stat.S_IRWXU)
        return vault_dir

    @staticmethod
    def _derive_aes_key(settings: Settings | None = None) -> bytes:
        cfg = settings or get_settings()
        material = (
            cfg.ai_config_encryption_key.strip()
            or cfg.backup_encryption_key.strip()
            or cfg.supabase_jwt_secret.strip()
        )
        if not material:
            raise RuntimeError("Missing server encryption key material for UserAIVault.")
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"careeros-ai-byok-vault-v1",
            info=b"aes-256-gcm-user-ai-config",
        )
        return hkdf.derive(material.encode("utf-8"))

    @staticmethod
    def _aad_for_user(user_id: uuid.UUID) -> bytes:
        return f"careeros:user_ai_vault:{user_id}".encode()

    @staticmethod
    def vault_file_name(user_id: uuid.UUID) -> str:
        return f"user_{user_id.hex}.enc"

    @classmethod
    def write_user_secret(
        cls,
        *,
        user_id: uuid.UUID,
        api_key: str,
        provider_code: str,
        settings: Settings | None = None,
    ) -> str:
        """Encrypt and atomically persist a user's BYOK credential file."""
        vault_dir = cls._resolve_vault_dir(settings)
        file_name = cls.vault_file_name(user_id)
        target_path = vault_dir / file_name
        tmp_path = vault_dir / f".{file_name}.{os.getpid()}.tmp"

        aes_key = cls._derive_aes_key(settings)
        nonce = os.urandom(12)
        payload = json.dumps(
            {
                "user_id": str(user_id),
                "provider_code": provider_code,
                "api_key": api_key.strip(),
            },
            separators=(",", ":"),
        ).encode("utf-8")
        ciphertext = AESGCM(aes_key).encrypt(nonce, payload, cls._aad_for_user(user_id))

        envelope = json.dumps(
            {
                "v": 1,
                "alg": "AES-256-GCM",
                "nonce": base64.b64encode(nonce).decode("ascii"),
                "ct": base64.b64encode(ciphertext).decode("ascii"),
            },
            separators=(",", ":"),
        )
        tmp_path.write_text(envelope, encoding="utf-8")
        with contextlib.suppress(OSError):
            os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
        os.replace(tmp_path, target_path)
        return file_name

    @classmethod
    def read_user_secret(
        cls,
        *,
        user_id: uuid.UUID,
        vault_file_name: str | None = None,
        settings: Settings | None = None,
    ) -> str | None:
        """Just-in-time decrypt the user's BYOK API key strictly bound to user_id."""
        vault_dir = cls._resolve_vault_dir(settings)
        expected_name = cls.vault_file_name(user_id)
        # Prevent path traversal or cross-user filename substitution
        if vault_file_name and vault_file_name != expected_name:
            return None
        target_path = vault_dir / expected_name
        if not target_path.exists():
            return None

        try:
            raw = json.loads(target_path.read_text(encoding="utf-8"))
            nonce = base64.b64decode(raw["nonce"])
            ciphertext = base64.b64decode(raw["ct"])
            aes_key = cls._derive_aes_key(settings)
            plaintext = AESGCM(aes_key).decrypt(nonce, ciphertext, cls._aad_for_user(user_id))
            data = json.loads(plaintext.decode("utf-8"))
            if str(data.get("user_id")) != str(user_id):
                return None
            secret = str(data.get("api_key") or "").strip()
            return secret or None
        except Exception:
            return None

    @classmethod
    def delete_user_secret(
        cls,
        *,
        user_id: uuid.UUID,
        settings: Settings | None = None,
    ) -> bool:
        """Securely overwrite and remove the user's encrypted vault file."""
        vault_dir = cls._resolve_vault_dir(settings)
        target_path = vault_dir / cls.vault_file_name(user_id)
        if not target_path.exists():
            return False
        try:
            size = target_path.stat().st_size
            if size > 0:
                target_path.write_bytes(os.urandom(size))
            target_path.unlink(missing_ok=True)
            return True
        except OSError:
            return False
