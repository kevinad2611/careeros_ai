import time
import uuid
from datetime import UTC, datetime
from decimal import Decimal
from typing import TypeVar

from fastapi import status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.modules.ai_gateway.models import (
    AIFeatureRoute,
    AIProviderCatalog,
    AIUsageLog,
    UserAIConfig,
)
from app.modules.ai_gateway.prompt_builder import PromptBuilder
from app.modules.ai_gateway.providers import (
    AIProviderError,
    BaseAIProvider,
    ClaudeProvider,
    GeminiProvider,
    GPT5Provider,
    OllamaProvider,
)
from app.modules.ai_gateway.providers.dynamic import DynamicAIProvider
from app.modules.ai_gateway.router import ModelRouter
from app.modules.ai_gateway.schemas import (
    AIFeature,
    AIProviderName,
    GatewayResponse,
    PromptSpec,
    ProviderCallResult,
)
from app.modules.ai_gateway.validator import OutputValidationError, OutputValidator
from app.modules.ai_gateway.vault import UserAIVault

T = TypeVar("T", bound=BaseModel)

# Approximate USD per 1M tokens for cost observability in ai_usage_logs
_COST_PER_MILLION_USD: dict[AIProviderName, tuple[Decimal, Decimal]] = {
    AIProviderName.OPENAI: (Decimal("2.50"), Decimal("10.00")),
    AIProviderName.ANTHROPIC: (Decimal("3.00"), Decimal("15.00")),
    AIProviderName.GOOGLE: (Decimal("1.25"), Decimal("5.00")),
    AIProviderName.OLLAMA: (Decimal("0.00"), Decimal("0.00")),
}


def _estimate_cost(provider: AIProviderName, prompt_tokens: int, completion_tokens: int) -> Decimal:
    in_rate, out_rate = _COST_PER_MILLION_USD[provider]
    million = Decimal("1000000")
    cost = (Decimal(prompt_tokens) * in_rate + Decimal(completion_tokens) * out_rate) / million
    return cost.quantize(Decimal("0.000001"))


class AIGatewayService:
    """Single entry point for all LLM invocations across CareerOS AI."""

    def __init__(
        self,
        providers: dict[AIProviderName, BaseAIProvider] | None = None,
        *,
        use_dynamic_routing: bool | None = None,
    ) -> None:
        self._use_dynamic_routing = (
            use_dynamic_routing if use_dynamic_routing is not None else (providers is None)
        )
        self._providers: dict[AIProviderName, BaseAIProvider] = providers or {
            AIProviderName.OPENAI: GPT5Provider(),
            AIProviderName.ANTHROPIC: ClaudeProvider(),
            AIProviderName.GOOGLE: GeminiProvider(),
            AIProviderName.OLLAMA: OllamaProvider(),
        }

    async def _try_dynamic_hybrid_tiers(
        self,
        *,
        db: AsyncSession,
        user_id: uuid.UUID,
        feature: AIFeature,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[T],
        billing_month: str,
        overall_start: float,
    ) -> GatewayResponse[T] | None:
        """Execute Cost-Optimized 3-Tier Hybrid Routing:
        - local_first: 1. Ollama Local (0 VND) -> 2. User BYOK -> 3. System Cloud
        - cloud_deep:  1. User BYOK Cloud -> 2. System Paid Cloud
        """
        settings = get_settings()
        try:
            route_row = await db.scalar(
                select(AIFeatureRoute).where(AIFeatureRoute.feature_code == feature.value)
            )
            user_cfg = await db.scalar(
                select(UserAIConfig).where(
                    UserAIConfig.user_id == user_id,
                    UserAIConfig.is_enabled.is_(True),
                )
            )
        except Exception:
            return None

        routing_tier = route_row.routing_tier if route_row else "cloud_deep"
        local_model = (
            route_row.local_model if route_row else settings.ollama_model_general
        )
        timeout = (
            float(route_row.timeout_seconds)
            if route_row
            else settings.ai_request_timeout_seconds
        )

        # Tier 1: Local Ollama (0 VND, non-billable) for local_first tasks
        if routing_tier == "local_first":
            ollama_enabled = True
            ollama_base_url = settings.ollama_base_url
            try:
                ollama_prov = await db.scalar(
                    select(AIProviderCatalog).where(AIProviderCatalog.code == "ollama")
                )
                if ollama_prov is not None:
                    ollama_enabled = bool(ollama_prov.is_enabled)
                    ollama_base_url = ollama_prov.default_base_url or settings.ollama_base_url
            except Exception:
                pass

            if ollama_enabled:
                from app.modules.ai_gateway.ollama_admin import OllamaAdminService

                ollama_token = OllamaAdminService.read_system_ollama_token(settings)
                try:
                    call_result = await DynamicAIProvider.generate_json(
                        provider_code="ollama",
                        protocol="ollama_native",
                        base_url=ollama_base_url,
                        model=local_model,
                        api_key=ollama_token,
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        timeout_seconds=min(timeout, 45.0),
                    )
                    validated = OutputValidator.parse_and_validate(
                        call_result.raw_text, response_schema
                    )
                    return await self._record_success(
                        db=db,
                        user_id=user_id,
                        feature=feature,
                        call_result=call_result,
                        validated=validated,
                        fallback_used=False,
                        billing_month=billing_month,
                        overall_start=overall_start,
                        billable=False,
                        override_cost_usd=Decimal("0"),
                    )
                except (AIProviderError, OutputValidationError):
                    pass

        # Tier 2: User's Optional BYOK AI Agent (encrypted vault, 0 system cost, non-billable)
        if user_cfg is not None:
            try:
                provider_row = await db.scalar(
                    select(AIProviderCatalog).where(
                        AIProviderCatalog.code == user_cfg.provider_code,
                        AIProviderCatalog.is_enabled.is_(True),
                    )
                )
            except Exception:
                provider_row = None

            if provider_row is not None and (
                routing_tier == "local_first" or provider_row.provider_type == "cloud"
            ):
                secret_key = (
                    UserAIVault.read_user_secret(
                        user_id=user_id,
                        vault_file_name=user_cfg.vault_file_name,
                        settings=settings,
                    )
                    if user_cfg.vault_file_name
                    else None
                )
                if not provider_row.requires_api_key or secret_key:
                    try:
                        call_result = await DynamicAIProvider.generate_json(
                            provider_code=provider_row.code,
                            protocol=provider_row.protocol,
                            base_url=user_cfg.base_url_override or provider_row.default_base_url,
                            model=user_cfg.model_code,
                            api_key=secret_key,
                            system_prompt=system_prompt,
                            user_prompt=user_prompt,
                            timeout_seconds=timeout,
                        )
                        validated = OutputValidator.parse_and_validate(
                            call_result.raw_text, response_schema
                        )
                        return await self._record_success(
                            db=db,
                            user_id=user_id,
                            feature=feature,
                            call_result=call_result,
                            validated=validated,
                            fallback_used=(routing_tier == "local_first"),
                            billing_month=billing_month,
                            overall_start=overall_start,
                            billable=False,
                            override_cost_usd=Decimal("0"),
                        )
                    except (AIProviderError, OutputValidationError):
                        pass

        return None

    async def execute(
        self,
        db: AsyncSession,
        *,
        user_id: uuid.UUID,
        feature: AIFeature,
        prompt_spec: PromptSpec,
        response_schema: type[T],
        billable: bool = True,
    ) -> GatewayResponse[T]:
        system_prompt, user_prompt = PromptBuilder.build(prompt_spec)
        route = ModelRouter.resolve(feature)
        billing_month = datetime.now(UTC).strftime("%Y-%m")
        overall_start = time.perf_counter()

        if self._use_dynamic_routing:
            hybrid_resp = await self._try_dynamic_hybrid_tiers(
                db=db,
                user_id=user_id,
                feature=feature,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                response_schema=response_schema,
                billing_month=billing_month,
                overall_start=overall_start,
            )
            if hybrid_resp is not None:
                return hybrid_resp

        attempts = [
            (route.primary_provider, route.primary_model, False),
            (route.fallback_provider, route.fallback_model, True),
        ]

        settings = get_settings()
        last_error_code = "AI_GATEWAY_ERROR"
        last_provider = route.primary_provider
        last_model = route.primary_model
        all_unconfigured = True
        tried_providers: set[AIProviderName] = set()

        async def _try_candidates(
            candidates: list[tuple[AIProviderName, str, bool]],
        ) -> GatewayResponse[T] | None:
            nonlocal last_error_code, last_provider, last_model, all_unconfigured
            for provider_name, model_name, is_fallback in candidates:
                tried_providers.add(provider_name)
                provider = self._providers[provider_name]
                last_provider = provider_name
                last_model = model_name
                try:
                    call_result = await provider.generate_json(
                        model=model_name,
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        timeout_seconds=route.timeout_seconds,
                    )
                    validated = OutputValidator.parse_and_validate(
                        call_result.raw_text, response_schema
                    )
                    return await self._record_success(
                        db=db,
                        user_id=user_id,
                        feature=feature,
                        call_result=call_result,
                        validated=validated,
                        fallback_used=is_fallback,
                        billing_month=billing_month,
                        overall_start=overall_start,
                        billable=billable,
                    )
                except AIProviderError as exc:
                    last_error_code = exc.code
                    if exc.code != "PROVIDER_NOT_CONFIGURED":
                        all_unconfigured = False
                    continue
                except OutputValidationError:
                    last_error_code = "INVALID_AI_JSON_OUTPUT"
                    all_unconfigured = False
                    continue
            return None

        response = await _try_candidates(attempts)
        if response is not None:
            return response

        if all_unconfigured:
            configured_fallbacks: list[tuple[AIProviderName, str, bool]] = []
            for candidate_provider, candidate_model, api_key in (
                (AIProviderName.OPENAI, settings.openai_model_primary, settings.openai_api_key),
                (
                    AIProviderName.ANTHROPIC,
                    settings.anthropic_model_primary,
                    settings.anthropic_api_key,
                ),
                (AIProviderName.GOOGLE, settings.gemini_model_primary, settings.gemini_api_key),
            ):
                if api_key and candidate_provider not in tried_providers:
                    configured_fallbacks.append((candidate_provider, candidate_model, True))

            if configured_fallbacks:
                response = await _try_candidates(configured_fallbacks)
                if response is not None:
                    return response

        total_latency_ms = int((time.perf_counter() - overall_start) * 1000)
        db.add(
            AIUsageLog(
                id=uuid.uuid4(),
                user_id=user_id,
                feature=feature.value,
                provider=last_provider.value,
                model=last_model,
                fallback_used=True,
                tokens=0,
                prompt_tokens=0,
                completion_tokens=0,
                cost=Decimal("0"),
                latency_ms=total_latency_ms,
                status="failed",
                billing_month=billing_month,
                billable=False,
                error_code=last_error_code,
            )
        )
        await db.flush()
        if last_error_code == "PROVIDER_NOT_CONFIGURED":
            message = (
                "Chưa cấu hình API key AI (OPENAI_API_KEY, ANTHROPIC_API_KEY hoặc GEMINI_API_KEY) "
                "trong backend/.env."
                if settings.app_env == "development"
                else "AI provider is not configured on the server."
            )
            raise AppException(
                code="AI_PROVIDER_NOT_CONFIGURED",
                message=message,
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        raise AppException(
            code="AI_SERVICE_UNAVAILABLE",
            message="AI service is temporarily unavailable. Please try again shortly.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    async def _record_success(
        self,
        *,
        db: AsyncSession,
        user_id: uuid.UUID,
        feature: AIFeature,
        call_result: ProviderCallResult,
        validated: T,
        fallback_used: bool,
        billing_month: str,
        overall_start: float,
        billable: bool = True,
        override_cost_usd: Decimal | None = None,
    ) -> GatewayResponse[T]:
        total_tokens = call_result.prompt_tokens + call_result.completion_tokens
        cost = (
            override_cost_usd
            if override_cost_usd is not None
            else _estimate_cost(
                call_result.provider,
                call_result.prompt_tokens,
                call_result.completion_tokens,
            )
        )
        latency_ms = max(call_result.latency_ms, int((time.perf_counter() - overall_start) * 1000))

        db.add(
            AIUsageLog(
                id=uuid.uuid4(),
                user_id=user_id,
                feature=feature.value,
                provider=call_result.provider.value,
                model=call_result.model,
                fallback_used=fallback_used,
                tokens=total_tokens,
                prompt_tokens=call_result.prompt_tokens,
                completion_tokens=call_result.completion_tokens,
                cost=cost,
                latency_ms=latency_ms,
                status="succeeded",
                billing_month=billing_month,
                billable=billable,
            )
        )
        await db.flush()

        return GatewayResponse(
            data=validated,
            provider=call_result.provider,
            model=call_result.model,
            fallback_used=fallback_used,
            prompt_tokens=call_result.prompt_tokens,
            completion_tokens=call_result.completion_tokens,
            total_tokens=total_tokens,
            cost_usd=cost,
            latency_ms=latency_ms,
        )
