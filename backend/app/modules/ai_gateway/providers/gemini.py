import time

import httpx

from app.core.config import get_settings
from app.modules.ai_gateway.providers.base import AIProviderError, BaseAIProvider
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult

_TRANSIENT_HTTP_CODES = {429, 500, 502, 503, 504}
_FALLBACK_GEMINI_MODELS = ("gemini-flash-lite-latest", "gemini-3.5-flash")


class GeminiProvider(BaseAIProvider):
    provider_name = AIProviderName.GOOGLE

    async def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> ProviderCallResult:
        settings = get_settings()
        if not settings.gemini_api_key:
            raise AIProviderError(
                self.provider_name,
                "PROVIDER_NOT_CONFIGURED",
                "GEMINI_API_KEY is not configured.",
            )

        candidate_models = [model] + [m for m in _FALLBACK_GEMINI_MODELS if m != model]
        last_error: AIProviderError | None = None

        for idx, active_model in enumerate(candidate_models):
            try:
                return await self._call_model(
                    api_key=settings.gemini_api_key,
                    model=active_model,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    timeout_seconds=timeout_seconds,
                )
            except AIProviderError as exc:
                last_error = exc
                is_retryable = exc.code in {
                    "PROVIDER_TIMEOUT",
                    "PROVIDER_NETWORK_ERROR",
                } or exc.code in {f"HTTP_{code}" for code in _TRANSIENT_HTTP_CODES}
                if not is_retryable or idx == len(candidate_models) - 1:
                    raise

        assert last_error is not None
        raise last_error

    async def _call_model(
        self,
        *,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
        timeout_seconds: float,
    ) -> ProviderCallResult:
        endpoint = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        )
        started = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                response = await client.post(
                    endpoint,
                    params={"key": api_key},
                    headers={"Content-Type": "application/json"},
                    json={
                        "system_instruction": {"parts": [{"text": system_prompt}]},
                        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                        "generationConfig": {"responseMimeType": "application/json"},
                    },
                )
        except httpx.TimeoutException as exc:
            raise AIProviderError(
                self.provider_name, "PROVIDER_TIMEOUT", "Gemini request timed out."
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
        candidates = data.get("candidates", [])
        if not candidates:
            raise AIProviderError(
                self.provider_name, "EMPTY_RESPONSE", "Gemini returned no candidates."
            )
        parts = candidates[0].get("content", {}).get("parts", [])
        raw_text = "".join(str(part.get("text", "")) for part in parts)
        usage = data.get("usageMetadata", {})
        return ProviderCallResult(
            provider=self.provider_name,
            model=model,
            raw_text=raw_text,
            prompt_tokens=int(usage.get("promptTokenCount", 0)),
            completion_tokens=int(usage.get("candidatesTokenCount", 0)),
            latency_ms=latency_ms,
        )
