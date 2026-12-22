import time

import httpx

from app.core.config import get_settings
from app.modules.ai_gateway.providers.base import AIProviderError, BaseAIProvider
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult


class OllamaProvider(BaseAIProvider):
    provider_name = AIProviderName.OLLAMA

    async def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> ProviderCallResult:
        settings = get_settings()
        base_url = settings.ollama_base_url.rstrip("/")

        started = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                response = await client.post(
                    f"{base_url}/api/chat",
                    json={
                        "model": model,
                        "stream": False,
                        "format": "json",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                    },
                )
        except httpx.TimeoutException as exc:
            raise AIProviderError(
                self.provider_name, "PROVIDER_TIMEOUT", "Ollama request timed out."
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
        raw_text = str(data.get("message", {}).get("content", ""))
        return ProviderCallResult(
            provider=self.provider_name,
            model=model,
            raw_text=raw_text,
            prompt_tokens=int(data.get("prompt_eval_count", 0)),
            completion_tokens=int(data.get("eval_count", 0)),
            latency_ms=latency_ms,
        )
