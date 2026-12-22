import time

import httpx

from app.core.config import get_settings
from app.modules.ai_gateway.providers.base import AIProviderError, BaseAIProvider
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult


class ClaudeProvider(BaseAIProvider):
    provider_name = AIProviderName.ANTHROPIC

    async def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> ProviderCallResult:
        settings = get_settings()
        if not settings.anthropic_api_key:
            raise AIProviderError(
                self.provider_name,
                "PROVIDER_NOT_CONFIGURED",
                "ANTHROPIC_API_KEY is not configured.",
            )

        started = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": settings.anthropic_api_key,
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "max_tokens": 4096,
                        "system": system_prompt,
                        "messages": [{"role": "user", "content": user_prompt}],
                    },
                )
        except httpx.TimeoutException as exc:
            raise AIProviderError(
                self.provider_name, "PROVIDER_TIMEOUT", "Anthropic request timed out."
            ) from exc
        except httpx.HTTPError as exc:
            raise AIProviderError(self.provider_name, "PROVIDER_NETWORK_ERROR", str(exc)) from exc

        latency_ms = int((time.perf_counter() - started) * 1000)
        if response.status_code >= 400:
            raise AIProviderError(
                self.provider_name,
                f"HTTP_{response.status_code}",
                response.text[:300],
            )

        data = response.json()
        blocks = data.get("content", [])
        text_parts = [str(b.get("text", "")) for b in blocks if b.get("type") == "text"]
        usage = data.get("usage", {})
        return ProviderCallResult(
            provider=self.provider_name,
            model=model,
            raw_text="".join(text_parts),
            prompt_tokens=int(usage.get("input_tokens", 0)),
            completion_tokens=int(usage.get("output_tokens", 0)),
            latency_ms=latency_ms,
        )
