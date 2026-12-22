import time

import httpx

from app.core.config import get_settings
from app.modules.ai_gateway.providers.base import AIProviderError, BaseAIProvider
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult


class GPT5Provider(BaseAIProvider):
    provider_name = AIProviderName.OPENAI

    async def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> ProviderCallResult:
        settings = get_settings()
        if not settings.openai_api_key:
            raise AIProviderError(
                self.provider_name,
                "PROVIDER_NOT_CONFIGURED",
                "OPENAI_API_KEY is not configured.",
            )

        started = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.openai_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                    },
                )
        except httpx.TimeoutException as exc:
            raise AIProviderError(
                self.provider_name, "PROVIDER_TIMEOUT", "OpenAI request timed out."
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
        content = str(data["choices"][0]["message"]["content"])
        usage = data.get("usage", {})
        return ProviderCallResult(
            provider=self.provider_name,
            model=model,
            raw_text=content,
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
            latency_ms=latency_ms,
        )
