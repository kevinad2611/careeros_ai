"""Dynamic AI Provider Catalog, Feature Routing Matrix, and Per-User BYOK Service."""

import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.ai_gateway.models import AIFeatureRoute, AIProviderCatalog, UserAIConfig
from app.modules.ai_gateway.providers.dynamic import DynamicAIProvider
from app.modules.ai_gateway.seed_catalog import DEFAULT_AI_FEATURE_ROUTES, DEFAULT_AI_PROVIDERS
from app.modules.ai_gateway.vault import UserAIVault, mask_secret


class AIModelOption(BaseModel):
    id: str = Field(..., min_length=1, max_length=120)
    name: str = Field(..., min_length=1, max_length=160)
    context_window: int = Field(default=32768, ge=1024)
    recommended_tier: str = Field(default="local_first")
    supports_json: bool = True


class AIProviderCatalogItem(BaseModel):
    id: uuid.UUID
    code: str
    name: str
    provider_type: str
    protocol: str
    default_base_url: str
    requires_api_key: bool
    auth_header_hint: str | None = None
    docs_url: str | None = None
    description_vi: str | None = None
    description_en: str | None = None
    models_json: list[dict[str, Any]]
    is_enabled: bool
    sort_order: int


class UpsertAIProviderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., min_length=2, max_length=48, pattern=r"^[a-z0-9][a-z0-9_-]{1,47}$")
    name: str = Field(..., min_length=2, max_length=120)
    provider_type: str = Field(..., pattern=r"^(local|cloud)$")
    protocol: str = Field(
        ...,
        pattern=r"^(ollama_native|openai_compatible|google_gemini|anthropic_messages)$",
    )
    default_base_url: str = Field(..., min_length=8, max_length=300)
    requires_api_key: bool = True
    auth_header_hint: str | None = Field(default=None, max_length=160)
    docs_url: str | None = Field(default=None, max_length=300)
    description_vi: str | None = Field(default=None, max_length=500)
    description_en: str | None = Field(default=None, max_length=500)
    models_json: list[AIModelOption] = Field(default_factory=list)
    is_enabled: bool = True
    sort_order: int = Field(default=20, ge=1, le=999)
    reason: str = Field(..., min_length=5, max_length=500)


class UpdateAIFeatureRouteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    routing_tier: str = Field(..., pattern=r"^(local_first|cloud_deep)$")
    local_model: str = Field(..., min_length=1, max_length=80)
    cloud_provider_code: str = Field(..., min_length=2, max_length=48)
    cloud_model: str = Field(..., min_length=1, max_length=80)
    fallback_provider_code: str = Field(..., min_length=2, max_length=48)
    fallback_model: str = Field(..., min_length=1, max_length=80)
    timeout_seconds: float = Field(default=60.0, ge=5.0, le=180.0)
    is_enabled: bool = True
    reason: str = Field(..., min_length=5, max_length=500)


class AIFeatureRouteItem(BaseModel):
    id: uuid.UUID
    feature_code: str
    display_name_vi: str
    display_name_en: str
    routing_tier: str
    local_model: str
    cloud_provider_code: str
    cloud_model: str
    fallback_provider_code: str
    fallback_model: str
    timeout_seconds: float
    is_enabled: bool


class UpsertUserAIConfigRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_code: str = Field(..., min_length=2, max_length=48)
    model_code: str = Field(..., min_length=1, max_length=120)
    api_key: str | None = Field(default=None, max_length=512)
    base_url_override: str | None = Field(default=None, max_length=300)
    is_enabled: bool = True
    prefer_local_ollama: bool = True


class UserAIConfigResponse(BaseModel):
    configured: bool
    provider_code: str | None = None
    provider_name: str | None = None
    model_code: str | None = None
    base_url_override: str | None = None
    masked_key_preview: str | None = None
    has_api_key: bool = False
    is_enabled: bool = False
    prefer_local_ollama: bool = True
    last_verified_at: datetime | None = None
    last_verify_status: str = "unverified"
    storage_security: str = "AES-256-GCM Per-User Isolated Vault (AAD=user_id)"


class AIRoutingService:
    """Manages dynamic AI provider catalog, Control Panel routing, and encrypted BYOK configs."""

    @staticmethod
    async def ensure_catalog_seeded(db: AsyncSession) -> None:
        now = datetime.now(UTC)
        existing_providers = set((await db.scalars(select(AIProviderCatalog.code))).all())
        inserted = False
        for item in DEFAULT_AI_PROVIDERS:
            if item["code"] not in existing_providers:
                db.add(
                    AIProviderCatalog(
                        id=uuid.uuid4(),
                        code=item["code"],
                        name=item["name"],
                        provider_type=item["provider_type"],
                        protocol=item["protocol"],
                        default_base_url=item["default_base_url"],
                        requires_api_key=item["requires_api_key"],
                        auth_header_hint=item.get("auth_header_hint"),
                        docs_url=item.get("docs_url"),
                        description_vi=item.get("description_vi"),
                        description_en=item.get("description_en"),
                        models_json=item["models_json"],
                        is_enabled=True,
                        sort_order=item["sort_order"],
                        created_at=now,
                        updated_at=now,
                    )
                )
                inserted = True

        existing_routes = set((await db.scalars(select(AIFeatureRoute.feature_code))).all())
        for route in DEFAULT_AI_FEATURE_ROUTES:
            if route["feature_code"] not in existing_routes:
                db.add(
                    AIFeatureRoute(
                        id=uuid.uuid4(),
                        feature_code=route["feature_code"],
                        display_name_vi=route["display_name_vi"],
                        display_name_en=route["display_name_en"],
                        routing_tier=route["routing_tier"],
                        local_model=route["local_model"],
                        cloud_provider_code=route["cloud_provider_code"],
                        cloud_model=route["cloud_model"],
                        fallback_provider_code=route["fallback_provider_code"],
                        fallback_model=route["fallback_model"],
                        timeout_seconds=route["timeout_seconds"],
                        is_enabled=True,
                        created_at=now,
                        updated_at=now,
                    )
                )
                inserted = True

        if inserted:
            await db.commit()

    @staticmethod
    def _map_provider(row: AIProviderCatalog) -> AIProviderCatalogItem:
        return AIProviderCatalogItem(
            id=row.id,
            code=row.code,
            name=row.name,
            provider_type=row.provider_type,
            protocol=row.protocol,
            default_base_url=row.default_base_url,
            requires_api_key=bool(row.requires_api_key),
            auth_header_hint=row.auth_header_hint,
            docs_url=row.docs_url,
            description_vi=row.description_vi,
            description_en=row.description_en,
            models_json=list(row.models_json or []),
            is_enabled=bool(row.is_enabled),
            sort_order=int(row.sort_order),
        )

    @staticmethod
    def _map_route(row: AIFeatureRoute) -> AIFeatureRouteItem:
        return AIFeatureRouteItem(
            id=row.id,
            feature_code=row.feature_code,
            display_name_vi=row.display_name_vi,
            display_name_en=row.display_name_en,
            routing_tier=row.routing_tier,
            local_model=row.local_model,
            cloud_provider_code=row.cloud_provider_code,
            cloud_model=row.cloud_model,
            fallback_provider_code=row.fallback_provider_code,
            fallback_model=row.fallback_model,
            timeout_seconds=float(row.timeout_seconds),
            is_enabled=bool(row.is_enabled),
        )

    @staticmethod
    async def list_public_catalog(db: AsyncSession) -> list[AIProviderCatalogItem]:
        await AIRoutingService.ensure_catalog_seeded(db)
        rows = list(
            (
                await db.scalars(
                    select(AIProviderCatalog)
                    .where(AIProviderCatalog.is_enabled.is_(True))
                    .order_by(AIProviderCatalog.sort_order.asc(), AIProviderCatalog.name.asc())
                )
            ).all()
        )
        return [AIRoutingService._map_provider(r) for r in rows]

    @staticmethod
    async def get_admin_overview(
        db: AsyncSession,
        *,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        await AIRoutingService.ensure_catalog_seeded(db)
        cfg = settings or get_settings()
        providers = list(
            (
                await db.scalars(
                    select(AIProviderCatalog).order_by(
                        AIProviderCatalog.sort_order.asc(), AIProviderCatalog.name.asc()
                    )
                )
            ).all()
        )
        routes = list(
            (
                await db.scalars(
                    select(AIFeatureRoute).order_by(
                        AIFeatureRoute.routing_tier.desc(), AIFeatureRoute.feature_code.asc()
                    )
                )
            ).all()
        )
        ollama_status = await DynamicAIProvider.check_ollama_status(cfg.ollama_base_url)
        return {
            "ollama_status": ollama_status,
            "providers": [
                AIRoutingService._map_provider(p).model_dump(mode="json") for p in providers
            ],
            "feature_routes": [
                AIRoutingService._map_route(r).model_dump(mode="json") for r in routes
            ],
        }

    @staticmethod
    async def admin_upsert_provider(
        db: AsyncSession,
        ctx: AdminContext,
        payload: UpsertAIProviderRequest,
    ) -> AIProviderCatalogItem:
        await AIRoutingService.ensure_catalog_seeded(db)
        clean_code = payload.code.strip().lower()
        row = await db.scalar(select(AIProviderCatalog).where(AIProviderCatalog.code == clean_code))
        now = datetime.now(UTC)
        models_dump = [m.model_dump(mode="json") for m in payload.models_json]
        before = {"name": row.name, "is_enabled": row.is_enabled} if row else None
        if row is None:
            row = AIProviderCatalog(
                id=uuid.uuid4(),
                code=clean_code,
                name=payload.name.strip(),
                provider_type=payload.provider_type,
                protocol=payload.protocol,
                default_base_url=payload.default_base_url.strip(),
                requires_api_key=payload.requires_api_key,
                auth_header_hint=payload.auth_header_hint,
                docs_url=payload.docs_url,
                description_vi=payload.description_vi,
                description_en=payload.description_en,
                models_json=models_dump,
                is_enabled=payload.is_enabled,
                sort_order=payload.sort_order,
                created_at=now,
                updated_at=now,
            )
            db.add(row)
        else:
            row.name = payload.name.strip()
            row.provider_type = payload.provider_type
            row.protocol = payload.protocol
            row.default_base_url = payload.default_base_url.strip()
            row.requires_api_key = payload.requires_api_key
            row.auth_header_hint = payload.auth_header_hint
            row.docs_url = payload.docs_url
            row.description_vi = payload.description_vi
            row.description_en = payload.description_en
            row.models_json = models_dump
            row.is_enabled = payload.is_enabled
            row.sort_order = payload.sort_order
            row.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action="ai_routing.provider.upserted",
            resource_type="ai_provider_catalog",
            resource_id=clean_code,
            before=before,
            after={
                "code": clean_code,
                "name": row.name,
                "is_enabled": row.is_enabled,
                "models_count": len(models_dump),
            },
            reason=payload.reason.strip(),
        )
        await db.commit()
        return AIRoutingService._map_provider(row)

    @staticmethod
    async def admin_update_feature_route(
        db: AsyncSession,
        ctx: AdminContext,
        feature_code: str,
        payload: UpdateAIFeatureRouteRequest,
    ) -> AIFeatureRouteItem:
        await AIRoutingService.ensure_catalog_seeded(db)
        row = await db.scalar(
            select(AIFeatureRoute).where(AIFeatureRoute.feature_code == feature_code.strip())
        )
        if row is None:
            raise AppException(
                code="AI_FEATURE_ROUTE_NOT_FOUND",
                message=f"AI feature route '{feature_code}' not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        before = {
            "routing_tier": row.routing_tier,
            "local_model": row.local_model,
            "cloud_provider_code": row.cloud_provider_code,
            "cloud_model": row.cloud_model,
        }
        row.routing_tier = payload.routing_tier
        row.local_model = payload.local_model.strip()
        row.cloud_provider_code = payload.cloud_provider_code.strip().lower()
        row.cloud_model = payload.cloud_model.strip()
        row.fallback_provider_code = payload.fallback_provider_code.strip().lower()
        row.fallback_model = payload.fallback_model.strip()
        row.timeout_seconds = payload.timeout_seconds
        row.is_enabled = payload.is_enabled
        row.updated_by = ctx.user.id
        row.updated_at = datetime.now(UTC)

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action="ai_routing.feature_route.updated",
            resource_type="ai_feature_route",
            resource_id=feature_code,
            before=before,
            after={
                "routing_tier": row.routing_tier,
                "local_model": row.local_model,
                "cloud_provider_code": row.cloud_provider_code,
                "cloud_model": row.cloud_model,
            },
            reason=payload.reason.strip(),
        )
        await db.commit()
        return AIRoutingService._map_route(row)

    @staticmethod
    async def get_user_ai_config(db: AsyncSession, *, user_id: uuid.UUID) -> UserAIConfigResponse:
        await AIRoutingService.ensure_catalog_seeded(db)
        cfg = await db.scalar(select(UserAIConfig).where(UserAIConfig.user_id == user_id))
        if cfg is None:
            return UserAIConfigResponse(configured=False)
        provider = await db.scalar(
            select(AIProviderCatalog).where(AIProviderCatalog.code == cfg.provider_code)
        )
        return UserAIConfigResponse(
            configured=True,
            provider_code=cfg.provider_code,
            provider_name=provider.name if provider else cfg.provider_code,
            model_code=cfg.model_code,
            base_url_override=cfg.base_url_override,
            masked_key_preview=cfg.masked_key_preview,
            has_api_key=bool(cfg.vault_file_name and cfg.masked_key_preview),
            is_enabled=bool(cfg.is_enabled),
            prefer_local_ollama=bool(cfg.prefer_local_ollama),
            last_verified_at=cfg.last_verified_at,
            last_verify_status=cfg.last_verify_status,
        )

    @staticmethod
    async def upsert_user_ai_config(
        db: AsyncSession,
        *,
        user_id: uuid.UUID,
        payload: UpsertUserAIConfigRequest,
        settings: Settings | None = None,
    ) -> UserAIConfigResponse:
        await AIRoutingService.ensure_catalog_seeded(db)
        clean_provider = payload.provider_code.strip().lower()
        provider = await db.scalar(
            select(AIProviderCatalog).where(
                AIProviderCatalog.code == clean_provider,
                AIProviderCatalog.is_enabled.is_(True),
            )
        )
        if provider is None:
            raise AppException(
                code="AI_PROVIDER_NOT_AVAILABLE",
                message=f"AI provider '{clean_provider}' is not enabled in catalog.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        existing = await db.scalar(select(UserAIConfig).where(UserAIConfig.user_id == user_id))
        clean_key = (payload.api_key or "").strip()
        if (
            provider.requires_api_key
            and not clean_key
            and (existing is None or not existing.vault_file_name)
        ):
            raise AppException(
                code="API_KEY_REQUIRED",
                message=f"Provider '{provider.name}' requires an API key.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        vault_file_name = existing.vault_file_name if existing else None
        masked_preview = existing.masked_key_preview if existing else None
        if clean_key:
            vault_file_name = UserAIVault.write_user_secret(
                user_id=user_id,
                api_key=clean_key,
                provider_code=clean_provider,
                settings=settings,
            )
            masked_preview = mask_secret(clean_key)

        now = datetime.now(UTC)
        clean_base_url = (payload.base_url_override or "").strip() or None
        if existing is None:
            existing = UserAIConfig(
                id=uuid.uuid4(),
                user_id=user_id,
                provider_code=clean_provider,
                model_code=payload.model_code.strip(),
                base_url_override=clean_base_url,
                masked_key_preview=masked_preview,
                vault_file_name=vault_file_name,
                is_enabled=payload.is_enabled,
                prefer_local_ollama=payload.prefer_local_ollama,
                last_verify_status="unverified",
                created_at=now,
                updated_at=now,
            )
            db.add(existing)
        else:
            existing.provider_code = clean_provider
            existing.model_code = payload.model_code.strip()
            existing.base_url_override = clean_base_url
            existing.masked_key_preview = masked_preview
            existing.vault_file_name = vault_file_name
            existing.is_enabled = payload.is_enabled
            existing.prefer_local_ollama = payload.prefer_local_ollama
            if clean_key:
                existing.last_verify_status = "unverified"
            existing.updated_at = now

        await db.commit()
        return await AIRoutingService.get_user_ai_config(db, user_id=user_id)

    @staticmethod
    async def test_user_ai_config(
        db: AsyncSession,
        *,
        user_id: uuid.UUID,
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        cfg_row = await db.scalar(select(UserAIConfig).where(UserAIConfig.user_id == user_id))
        if cfg_row is None:
            raise AppException(
                code="USER_AI_CONFIG_NOT_FOUND",
                message="You have not configured a personal AI Agent yet.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        provider = await db.scalar(
            select(AIProviderCatalog).where(AIProviderCatalog.code == cfg_row.provider_code)
        )
        if provider is None:
            raise AppException(
                code="AI_PROVIDER_NOT_AVAILABLE",
                message="Configured AI provider is no longer available.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        secret_key = (
            UserAIVault.read_user_secret(
                user_id=user_id,
                vault_file_name=cfg_row.vault_file_name,
                settings=settings,
            )
            if cfg_row.vault_file_name
            else None
        )
        base_url = cfg_row.base_url_override or provider.default_base_url
        result = await DynamicAIProvider.test_connection(
            provider_code=provider.code,
            protocol=provider.protocol,
            base_url=base_url,
            model=cfg_row.model_code,
            api_key=secret_key,
        )
        cfg_row.last_verified_at = datetime.now(UTC)
        cfg_row.last_verify_status = "verified" if result["ok"] else "failed"
        cfg_row.updated_at = datetime.now(UTC)
        await db.commit()
        return result

    @staticmethod
    async def delete_user_ai_config(
        db: AsyncSession,
        *,
        user_id: uuid.UUID,
        settings: Settings | None = None,
    ) -> dict[str, bool]:
        UserAIVault.delete_user_secret(user_id=user_id, settings=settings)
        cfg_row = await db.scalar(select(UserAIConfig).where(UserAIConfig.user_id == user_id))
        if cfg_row is not None:
            await db.delete(cfg_row)
            await db.commit()
        return {"deleted": True}
