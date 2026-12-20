"""Hardened Control Panel Ollama Local AI Configuration & Live Telemetry Service.

Security invariants:
- Strict SSRF guard on `base_url`: allows only http(s) loopback, Docker/RFC1918 private hosts,
  or explicit HTTPS endpoints; blocks cloud metadata IPs (169.254.169.254, link-local, 0.0.0.0),
  userinfo credentials in URL, query/fragment injection, and disables HTTP redirects.
- Optional bearer token for reverse-proxied Ollama is encrypted via AES-256-GCM into an
  isolated server vault file (`system_ollama.enc`, AAD='careeros:system_ollama_vault') —
  NEVER stored in PostgreSQL plaintext and NEVER returned to clients.
- Every configuration mutation requires RBAC `ai_governance:write` and writes an immutable
  `admin_audit_events` record.
"""

import ipaddress
import re
import uuid
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlparse

import httpx
from fastapi import status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.modules.admin.models import ConfigVersion
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.ai_gateway.models import AIFeatureRoute, AIProviderCatalog
from app.modules.ai_gateway.providers.dynamic import DynamicAIProvider
from app.modules.ai_gateway.routing_service import AIRoutingService
from app.modules.ai_gateway.vault import UserAIVault, mask_secret

_SYSTEM_OLLAMA_VAULT_UUID = uuid.UUID("00000000-0000-0000-0000-000000000114")
_MODEL_NAME_RE = re.compile(r"^[a-zA-Z0-9._:/-]{2,120}$")
_BLOCKED_HOSTS = {
    "169.254.169.254",
    "100.100.100.200",
    "metadata.google.internal",
    "metadata.goog",
    "0.0.0.0",
}
_ALLOWED_LOCAL_HOSTNAMES = {"localhost", "host.docker.internal", "ollama"}


def validate_ollama_base_url(raw_url: str) -> str:
    """Validate Ollama base URL strictly to prevent SSRF and credential-in-URL leaks."""
    cleaned = raw_url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"}:
        raise AppException(
            code="INVALID_OLLAMA_URL",
            message="Ollama Base URL must use http:// or https://.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    if not parsed.hostname:
        raise AppException(
            code="INVALID_OLLAMA_URL",
            message="Ollama Base URL must include a valid host.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise AppException(
            code="INVALID_OLLAMA_URL",
            message="Ollama Base URL must not contain embedded credentials, query, or fragment.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    host = parsed.hostname.lower()
    if host in _BLOCKED_HOSTS:
        raise AppException(
            code="SSRF_BLOCKED_HOST",
            message="Target host is blocked by SSRF security policy.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    # Check IP literals strictly
    try:
        ip_obj = ipaddress.ip_address(host)
        if ip_obj.is_link_local or ip_obj.is_multicast or ip_obj.is_unspecified:
            raise AppException(
                code="SSRF_BLOCKED_IP",
                message="Link-local, multicast, or unspecified IPs are blocked by SSRF policy.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        if parsed.scheme == "http" and not (ip_obj.is_loopback or ip_obj.is_private):
            raise AppException(
                code="INSECURE_REMOTE_OLLAMA_HTTP",
                message="Non-private remote Ollama endpoints must use HTTPS.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    except ValueError:
        # Hostname (non-IP): plain HTTP is only allowed for trusted local/docker hostnames
        if parsed.scheme == "http" and host not in _ALLOWED_LOCAL_HOSTNAMES:
            raise AppException(
                code="INSECURE_REMOTE_OLLAMA_HTTP",
                message=(
                    "Plain HTTP is only permitted for localhost / host.docker.internal / ollama. "
                    "Use HTTPS for remote hosts."
                ),
                status_code=status.HTTP_400_BAD_REQUEST,
            ) from None

    return cleaned


class UpdateOllamaAdminConfigRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_enabled: bool = True
    base_url: str = Field(..., min_length=8, max_length=300)
    default_local_model: str = Field(..., min_length=2, max_length=120)
    timeout_seconds: float = Field(default=60.0, ge=5.0, le=180.0)
    auth_token: str | None = Field(default=None, max_length=512)
    clear_auth_token: bool = False
    apply_model_to_all_local_features: bool = False
    reason: str = Field(..., min_length=5, max_length=500)


class TestOllamaConnectionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str | None = Field(default=None, min_length=2, max_length=120)


class OllamaAdminService:
    """Manages Control Panel Ollama configuration, live telemetry, and model sync."""

    CONFIG_KEY = "ai.ollama.settings"

    @staticmethod
    def _auth_headers(token: str | None) -> dict[str, str]:
        if not token:
            return {}
        return {"Authorization": f"Bearer {token}"}

    @staticmethod
    def read_system_ollama_token(settings: Settings | None = None) -> str | None:
        return UserAIVault.read_user_secret(
            user_id=_SYSTEM_OLLAMA_VAULT_UUID,
            settings=settings,
        )

    @staticmethod
    async def _probe_ollama_telemetry(
        base_url: str,
        *,
        token: str | None = None,
    ) -> dict[str, Any]:
        headers = OllamaAdminService._auth_headers(token)
        clean_url = base_url.rstrip("/")
        version: str | None = None
        installed_models: list[dict[str, Any]] = []
        running_models: list[dict[str, Any]] = []
        try:
            async with httpx.AsyncClient(timeout=3.0, follow_redirects=False) as client:
                tags_resp = await client.get(f"{clean_url}/api/tags", headers=headers)
                tags_resp.raise_for_status()
                tags_data = tags_resp.json()
                for m in tags_data.get("models") or []:
                    details = m.get("details") or {}
                    size_bytes = int(m.get("size") or 0)
                    installed_models.append(
                        {
                            "name": str(m.get("name") or ""),
                            "size_gb": round(size_bytes / (1024**3), 2),
                            "parameter_size": str(details.get("parameter_size") or ""),
                            "quantization": str(details.get("quantization_level") or ""),
                            "family": str(details.get("family") or ""),
                            "modified_at": m.get("modified_at"),
                        }
                    )

                try:
                    ver_resp = await client.get(f"{clean_url}/api/version", headers=headers)
                    if ver_resp.status_code == 200:
                        version = str(ver_resp.json().get("version") or "")
                except Exception:
                    pass

                try:
                    ps_resp = await client.get(f"{clean_url}/api/ps", headers=headers)
                    if ps_resp.status_code == 200:
                        for rm in ps_resp.json().get("models") or []:
                            vram_bytes = int(rm.get("size_vram") or 0)
                            running_models.append(
                                {
                                    "name": str(rm.get("name") or ""),
                                    "size_vram_gb": round(vram_bytes / (1024**3), 2),
                                    "expires_at": rm.get("expires_at"),
                                }
                            )
                except Exception:
                    pass

            return {
                "reachable": True,
                "version": version,
                "installed_models": installed_models,
                "running_models": running_models,
                "error": None,
            }
        except Exception as exc:
            return {
                "reachable": False,
                "version": None,
                "installed_models": [],
                "running_models": [],
                "error": type(exc).__name__,
            }

    @staticmethod
    async def get_admin_ollama_config(
        db: AsyncSession,
        *,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        await AIRoutingService.ensure_catalog_seeded(db)
        cfg = settings or get_settings()
        provider = await db.scalar(
            select(AIProviderCatalog).where(AIProviderCatalog.code == "ollama")
        )
        cfg_ver = await db.scalar(
            select(ConfigVersion)
            .where(
                ConfigVersion.config_key == OllamaAdminService.CONFIG_KEY,
                ConfigVersion.is_active.is_(True),
            )
            .order_by(ConfigVersion.version.desc())
        )
        val_json = (cfg_ver.value_json if cfg_ver and isinstance(cfg_ver.value_json, dict) else {})
        base_url = (
            provider.default_base_url if provider else cfg.ollama_base_url
        ) or cfg.ollama_base_url
        is_enabled = bool(provider.is_enabled) if provider else True
        default_local_model = str(val_json.get("default_local_model") or "qwen2.5:3b")
        timeout_seconds = float(val_json.get("timeout_seconds") or 60.0)
        masked_token = val_json.get("masked_token_preview")

        token = OllamaAdminService.read_system_ollama_token(cfg)
        telemetry = await OllamaAdminService._probe_ollama_telemetry(base_url, token=token)

        local_routes = list(
            (
                await db.scalars(
                    select(AIFeatureRoute).where(AIFeatureRoute.routing_tier == "local_first")
                )
            ).all()
        )
        return {
            "is_enabled": is_enabled,
            "base_url": base_url,
            "default_local_model": default_local_model,
            "timeout_seconds": timeout_seconds,
            "has_auth_token": bool(token),
            "masked_token_preview": masked_token if token else None,
            "config_version": int(cfg_ver.version) if cfg_ver else 0,
            "local_first_features_count": len(local_routes),
            "catalog_models": list(provider.models_json or []) if provider else [],
            "telemetry": telemetry,
            "security_policy": {
                "ssrf_guard": (
                    "Enabled (blocks 169.254.169.254, link-local, non-HTTPS remote, redirects)"
                ),
                "token_storage": "AES-256-GCM Isolated Server Vault (zero DB plaintext)",
            },
        }

    @staticmethod
    async def update_admin_ollama_config(
        db: AsyncSession,
        ctx: AdminContext,
        payload: UpdateOllamaAdminConfigRequest,
        *,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        await AIRoutingService.ensure_catalog_seeded(db)
        cfg = settings or get_settings()
        validated_url = validate_ollama_base_url(payload.base_url)
        clean_model = payload.default_local_model.strip()
        if not _MODEL_NAME_RE.match(clean_model):
            raise AppException(
                code="INVALID_MODEL_NAME",
                message="Model name contains unsupported characters.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        provider = await db.scalar(
            select(AIProviderCatalog).where(AIProviderCatalog.code == "ollama")
        )
        now = datetime.now(UTC)
        before_state = {
            "base_url": provider.default_base_url if provider else cfg.ollama_base_url,
            "is_enabled": bool(provider.is_enabled) if provider else True,
        }
        if provider is not None:
            provider.default_base_url = validated_url
            provider.is_enabled = payload.is_enabled
            provider.updated_at = now

        # Handle optional encrypted proxy auth token
        masked_preview: str | None = None
        if payload.clear_auth_token:
            UserAIVault.delete_user_secret(user_id=_SYSTEM_OLLAMA_VAULT_UUID, settings=cfg)
        elif payload.auth_token and payload.auth_token.strip():
            UserAIVault.write_user_secret(
                user_id=_SYSTEM_OLLAMA_VAULT_UUID,
                api_key=payload.auth_token.strip(),
                provider_code="ollama",
                settings=cfg,
            )
            masked_preview = mask_secret(payload.auth_token.strip())
        else:
            existing_token = OllamaAdminService.read_system_ollama_token(cfg)
            masked_preview = mask_secret(existing_token) if existing_token else None

        # Versioned config snapshot in config_versions
        prev_cfgs = list(
            (
                await db.scalars(
                    select(ConfigVersion).where(
                        ConfigVersion.config_key == OllamaAdminService.CONFIG_KEY,
                        ConfigVersion.is_active.is_(True),
                    )
                )
            ).all()
        )
        max_ver = 0
        for pc in prev_cfgs:
            pc.is_active = False
            max_ver = max(max_ver, int(pc.version))
        db.add(
            ConfigVersion(
                id=uuid.uuid4(),
                config_key=OllamaAdminService.CONFIG_KEY,
                category="ai_gateway",
                version=max_ver + 1,
                value_json={
                    "base_url": validated_url,
                    "is_enabled": payload.is_enabled,
                    "default_local_model": clean_model,
                    "timeout_seconds": payload.timeout_seconds,
                    "masked_token_preview": masked_preview,
                },
                is_active=True,
                change_reason=payload.reason.strip(),
                created_by=ctx.user.id,
                created_at=now,
            )
        )

        if payload.apply_model_to_all_local_features:
            await db.execute(
                update(AIFeatureRoute)
                .where(AIFeatureRoute.routing_tier == "local_first")
                .values(
                    local_model=clean_model,
                    timeout_seconds=payload.timeout_seconds,
                    updated_by=ctx.user.id,
                    updated_at=now,
                )
            )

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action="ai_routing.ollama.config_updated",
            resource_type="ollama_config",
            resource_id="ollama",
            before=before_state,
            after={
                "base_url": validated_url,
                "is_enabled": payload.is_enabled,
                "default_local_model": clean_model,
                "timeout_seconds": payload.timeout_seconds,
                "apply_model_to_all_local_features": payload.apply_model_to_all_local_features,
                "has_auth_token": bool(masked_preview),
            },
            reason=payload.reason.strip(),
        )
        await db.commit()
        return await OllamaAdminService.get_admin_ollama_config(db, settings=cfg)

    @staticmethod
    async def test_admin_ollama_connection(
        db: AsyncSession,
        *,
        model_override: str | None = None,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        cfg_data = await OllamaAdminService.get_admin_ollama_config(db, settings=settings)
        model = (model_override or cfg_data["default_local_model"]).strip()
        if not _MODEL_NAME_RE.match(model):
            raise AppException(
                code="INVALID_MODEL_NAME",
                message="Model name contains unsupported characters.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        token = OllamaAdminService.read_system_ollama_token(settings)
        return await DynamicAIProvider.test_connection(
            provider_code="ollama",
            protocol="ollama_native",
            base_url=cfg_data["base_url"],
            model=model,
            api_key=token,
        )

    @staticmethod
    async def sync_installed_models_to_catalog(
        db: AsyncSession,
        ctx: AdminContext,
        *,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        cfg_data = await OllamaAdminService.get_admin_ollama_config(db, settings=settings)
        telemetry = cfg_data["telemetry"]
        if not telemetry["reachable"]:
            raise AppException(
                code="OLLAMA_UNREACHABLE",
                message=f"Cannot reach Ollama at {cfg_data['base_url']}.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        provider = await db.scalar(
            select(AIProviderCatalog).where(AIProviderCatalog.code == "ollama")
        )
        if provider is None:
            raise AppException(
                code="OLLAMA_PROVIDER_MISSING",
                message="Ollama provider entry missing in catalog.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        existing = list(provider.models_json or [])
        existing_ids = {str(m.get("id")) for m in existing}
        added: list[str] = []
        for m in telemetry["installed_models"]:
            name = m["name"]
            if name and name not in existing_ids:
                existing.insert(
                    0,
                    {
                        "id": name,
                        "name": f"{name} ({m['size_gb']} GB · Local)",
                        "context_window": 32768,
                        "recommended_tier": "local_first",
                        "supports_json": True,
                    },
                )
                added.append(name)
                existing_ids.add(name)

        provider.models_json = existing
        provider.updated_at = datetime.now(UTC)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action="ai_routing.ollama.models_synced",
            resource_type="ai_provider_catalog",
            resource_id="ollama",
            after={"added_models": added, "total_catalog_models": len(existing)},
            reason="Sync live installed Ollama models into dynamic catalog",
        )
        await db.commit()
        return {
            "added_models": added,
            "total_catalog_models": len(existing),
        }
