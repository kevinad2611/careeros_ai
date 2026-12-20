"""Dynamic multi-protocol AI provider executor & live Ollama health inspector.

Supports:
- `ollama_native` (Ollama `/api/chat` with `format: "json"`)
- `openai_compatible` (OpenAI, DeepSeek, Groq, OpenRouter, Mistral, xAI, LM Studio, vLLM, Custom)
- `google_gemini` (Google Generative Language API `generateContent` JSON mode)
- `anthropic_messages` (Anthropic `/v1/messages`)

Security: API keys are held transiently in memory only for the outbound HTTPS call
and are NEVER logged or included in raised error messages.
"""

import re
import time
from typing import Any

import httpx

from app.modules.ai_gateway.providers.base import AIProviderError
from app.modules.ai_gateway.schemas import AIProviderName, ProviderCallResult

_THINK_TAG_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def strip_reasoning_tags(raw_text: str) -> str:
    """Remove `<think>...</think>` blocks emitted by reasoning models (e.g. DeepSeek-R1)."""
    return _THINK_TAG_RE.sub("", raw_text).strip()


def _map_provider_enum(provider_code: str) -> AIProviderName:
    clean = provider_code.strip().lower()
    if clean == "ollama":
        return AIProviderName.OLLAMA
    if clean == "google":
        return AIProviderName.GOOGLE
    if clean == "anthropic":
        return AIProviderName.ANTHROPIC
    return AIProviderName.OPENAI


class DynamicAIProvider:
    """Executes structured JSON requests against any catalog-defined AI provider."""

    @staticmethod
    async def check_ollama_status(base_url: str) -> dict[str, Any]:
        clean_url = base_url.rstrip("/")
        try:
            async with httpx.AsyncClient(timeout=2.5) as client:
                resp = await client.get(f"{clean_url}/api/tags")
                resp.raise_for_status()
                payload = resp.json()
            raw_models = payload.get("models") or []
            installed = [str(m.get("name")) for m in raw_models if m.get("name")]
            return {
                "reachable": True,
                "base_url": clean_url,
                "installed_models": installed,
                "error": None,
            }
        except Exception as exc:
            return {
                "reachable": False,
                "base_url": clean_url,
                "installed_models": [],
                "error": type(exc).__name__,
            }

    @staticmethod
    async def generate_json(
        *,
        provider_code: str,
        protocol: str,
        base_url: str,
        model: str,
        api_key: str | None,
        system_prompt: str,
        user_prompt: str,
        timeout_seconds: float = 45.0,
    ) -> ProviderCallResult:
        provider_enum = _map_provider_enum(provider_code)
        clean_url = base_url.rstrip("/")
        started = time.perf_counter()

        try:
            async with httpx.AsyncClient(timeout=timeout_seconds, follow_redirects=False) as client:
                if protocol == "ollama_native":
                    ollama_headers: dict[str, str] = {"Content-Type": "application/json"}
                    if api_key:
                        ollama_headers["Authorization"] = f"Bearer {api_key}"
                    resp = await client.post(
                        f"{clean_url}/api/chat",
                        headers=ollama_headers,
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
                    if resp.status_code >= 400:
                        raise AIProviderError(
                            provider_enum, f"HTTP_{resp.status_code}", resp.text[:250]
                        )
                    data = resp.json()
                    raw_text = strip_reasoning_tags(str(data.get("message", {}).get("content", "")))
                    return ProviderCallResult(
                        provider=provider_enum,
                        model=model,
                        raw_text=raw_text,
                        prompt_tokens=int(data.get("prompt_eval_count", 0)),
                        completion_tokens=int(data.get("eval_count", 0)),
                        latency_ms=int((time.perf_counter() - started) * 1000),
                    )

                if protocol == "google_gemini":
                    if not api_key:
                        raise AIProviderError(
                            provider_enum, "PROVIDER_NOT_CONFIGURED", "Missing Gemini API key."
                        )
                    endpoint = (
                        f"{clean_url}/models/{model}:generateContent"
                        if "/v1" in clean_url
                        else f"{clean_url}/v1beta/models/{model}:generateContent"
                    )
                    resp = await client.post(
                        endpoint,
                        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                        json={
                            "system_instruction": {"parts": [{"text": system_prompt}]},
                            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                            "generationConfig": {
                                "responseMimeType": "application/json",
                                "temperature": 0.2,
                            },
                        },
                    )
                    if resp.status_code >= 400:
                        raise AIProviderError(
                            provider_enum, f"HTTP_{resp.status_code}", resp.text[:250]
                        )
                    data = resp.json()
                    candidates = data.get("candidates") or []
                    parts = (
                        candidates[0].get("content", {}).get("parts", []) if candidates else []
                    )
                    raw_text = strip_reasoning_tags(
                        "".join(str(p.get("text", "")) for p in parts)
                    )
                    usage = data.get("usageMetadata") or {}
                    return ProviderCallResult(
                        provider=provider_enum,
                        model=model,
                        raw_text=raw_text,
                        prompt_tokens=int(usage.get("promptTokenCount", 0)),
                        completion_tokens=int(usage.get("candidatesTokenCount", 0)),
                        latency_ms=int((time.perf_counter() - started) * 1000),
                    )

                if protocol == "anthropic_messages":
                    if not api_key:
                        raise AIProviderError(
                            provider_enum, "PROVIDER_NOT_CONFIGURED", "Missing Anthropic API key."
                        )
                    resp = await client.post(
                        f"{clean_url}/messages",
                        headers={
                            "x-api-key": api_key,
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
                    if resp.status_code >= 400:
                        raise AIProviderError(
                            provider_enum, f"HTTP_{resp.status_code}", resp.text[:250]
                        )
                    data = resp.json()
                    blocks = data.get("content") or []
                    raw_text = strip_reasoning_tags(
                        "".join(
                            str(b.get("text", "")) for b in blocks if b.get("type") == "text"
                        )
                    )
                    usage = data.get("usage") or {}
                    return ProviderCallResult(
                        provider=provider_enum,
                        model=model,
                        raw_text=raw_text,
                        prompt_tokens=int(usage.get("input_tokens", 0)),
                        completion_tokens=int(usage.get("output_tokens", 0)),
                        latency_ms=int((time.perf_counter() - started) * 1000),
                    )

                # Default: openai_compatible (OpenAI, DeepSeek, Groq, OpenRouter, Mistral, xAI)
                headers: dict[str, str] = {"Content-Type": "application/json"}
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                body: dict[str, Any] = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.2,
                }
                if not model.startswith(("o1", "o3", "o4", "deepseek-reasoner")):
                    body["response_format"] = {"type": "json_object"}
                resp = await client.post(
                    f"{clean_url}/chat/completions",
                    headers=headers,
                    json=body,
                )
                if resp.status_code >= 400:
                    raise AIProviderError(
                        provider_enum, f"HTTP_{resp.status_code}", resp.text[:250]
                    )
                data = resp.json()
                choices = data.get("choices") or []
                raw_text = strip_reasoning_tags(
                    str(choices[0].get("message", {}).get("content", "")) if choices else ""
                )
                usage = data.get("usage") or {}
                return ProviderCallResult(
                    provider=provider_enum,
                    model=model,
                    raw_text=raw_text,
                    prompt_tokens=int(usage.get("prompt_tokens", 0)),
                    completion_tokens=int(usage.get("completion_tokens", 0)),
                    latency_ms=int((time.perf_counter() - started) * 1000),
                )
        except AIProviderError:
            raise
        except httpx.TimeoutException as exc:
            raise AIProviderError(
                provider_enum, "PROVIDER_TIMEOUT", f"{provider_code} request timed out."
            ) from exc
        except httpx.HTTPError as exc:
            raise AIProviderError(
                provider_enum, "PROVIDER_NETWORK_ERROR", type(exc).__name__
            ) from exc

    @classmethod
    async def test_connection(
        cls,
        *,
        provider_code: str,
        protocol: str,
        base_url: str,
        model: str,
        api_key: str | None,
    ) -> dict[str, Any]:
        started = time.perf_counter()
        try:
            res = await cls.generate_json(
                provider_code=provider_code,
                protocol=protocol,
                base_url=base_url,
                model=model,
                api_key=api_key,
                system_prompt="You are a connectivity test probe. Output valid JSON only.",
                user_prompt='Return strictly {"ok": true}',
                timeout_seconds=12.0,
            )
            return {
                "ok": bool(res.raw_text.strip()),
                "latency_ms": res.latency_ms,
                "message": f"Connected to {provider_code} ({model}) in {res.latency_ms}ms.",
            }
        except AIProviderError as exc:
            return {
                "ok": False,
                "latency_ms": int((time.perf_counter() - started) * 1000),
                "message": f"{exc.code}: {exc.message[:160]}",
            }
