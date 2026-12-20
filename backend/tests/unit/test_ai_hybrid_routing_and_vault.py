"""Unit & Security tests for Per-User AES-256-GCM AI Vault and 3-Tier Hybrid Routing."""

import uuid
from decimal import Decimal
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pydantic import BaseModel

from app.core.config import Settings
from app.core.exceptions import AppException
from app.modules.ai_gateway.models import (
    AIFeatureRoute,
    AIProviderCatalog,
    AIUsageLog,
    UserAIConfig,
)
from app.modules.ai_gateway.ollama_admin import (
    _SYSTEM_OLLAMA_VAULT_UUID,
    OllamaAdminService,
    validate_ollama_base_url,
)
from app.modules.ai_gateway.providers.base import AIProviderError
from app.modules.ai_gateway.schemas import (
    AIFeature,
    AIProviderName,
    PromptSpec,
    ProviderCallResult,
)
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.ai_gateway.vault import UserAIVault, mask_secret


class _DummyOutput(BaseModel):
    summary: str


def _sample_prompt() -> PromptSpec:
    return PromptSpec(
        role="Test Coach",
        context={"lang": "vi"},
        task="Return summary",
        constraints=["JSON only"],
        output_schema=_DummyOutput.model_json_schema(),
        validation=["non-empty"],
    )


def test_user_ai_vault_aes256_gcm_isolation_and_aad_binding(tmp_path: Path) -> None:
    """Vault file must not contain plaintext key and must reject cross-user AAD tampering."""
    cfg = Settings(
        ai_user_vault_dir=str(tmp_path),
        ai_config_encryption_key="test-master-key-32-bytes-minimum-ok",
    )
    user_a = uuid.uuid4()
    user_b = uuid.uuid4()
    raw_secret = "sk-proj-super-secret-byok-key-987654321"

    file_name = UserAIVault.write_user_secret(
        user_id=user_a,
        api_key=raw_secret,
        provider_code="openai",
        settings=cfg,
    )
    vault_file = tmp_path / file_name
    assert vault_file.exists()
    raw_disk = vault_file.read_text(encoding="utf-8")
    assert raw_secret not in raw_disk
    assert '"alg":"AES-256-GCM"' in raw_disk

    # Owner decrypts cleanly
    assert (
        UserAIVault.read_user_secret(user_id=user_a, vault_file_name=file_name, settings=cfg)
        == raw_secret
    )

    # Cross-user filename swap MUST fail (filename guard + GCM AAD mismatch)
    assert (
        UserAIVault.read_user_secret(user_id=user_b, vault_file_name=file_name, settings=cfg)
        is None
    )
    # Even if attacker copies User A's file to User B's expected filename, GCM AAD rejects it
    (tmp_path / UserAIVault.vault_file_name(user_b)).write_text(raw_disk, encoding="utf-8")
    assert UserAIVault.read_user_secret(user_id=user_b, settings=cfg) is None

    # Masking & secure delete
    assert mask_secret(raw_secret) == "sk-pr••••4321"
    assert UserAIVault.delete_user_secret(user_id=user_a, settings=cfg) is True
    assert not vault_file.exists()


async def test_hybrid_routing_local_first_uses_ollama_zero_cost_non_billable() -> None:
    """local_first tasks must try Ollama Local first with cost=0 and billable=False."""
    user_id = uuid.uuid4()
    route_row = AIFeatureRoute(
        id=uuid.uuid4(),
        feature_code="cv_rewrite",
        display_name_vi="Tạo CV",
        display_name_en="CV Rewrite",
        routing_tier="local_first",
        local_model="qwen2.5:7b",
        cloud_provider_code="google",
        cloud_model="gemini-2.5-flash",
        fallback_provider_code="anthropic",
        fallback_model="claude-sonnet-4-20250514",
        timeout_seconds=45.0,
        is_enabled=True,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[route_row, None, None])
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()

    gateway = AIGatewayService(use_dynamic_routing=True)
    with patch(
        "app.modules.ai_gateway.service.DynamicAIProvider.generate_json",
        new=AsyncMock(
            return_value=ProviderCallResult(
                provider=AIProviderName.OLLAMA,
                model="qwen2.5:7b",
                raw_text='{"summary": "Generated locally by Ollama"}',
                prompt_tokens=120,
                completion_tokens=80,
                latency_ms=420,
            )
        ),
    ) as dyn_spy:
        res = await gateway.execute(
            mock_db,
            user_id=user_id,
            feature=AIFeature.CV_REWRITE,
            prompt_spec=_sample_prompt(),
            response_schema=_DummyOutput,
            billable=True,
        )

    assert res.provider == AIProviderName.OLLAMA
    assert res.model == "qwen2.5:7b"
    assert res.cost_usd == Decimal("0")
    dyn_spy.assert_awaited_once()
    usage_logs = [
        call.args[0]
        for call in mock_db.add.call_args_list
        if isinstance(call.args[0], AIUsageLog)
    ]
    assert len(usage_logs) == 1
    assert usage_logs[0].billable is False
    assert usage_logs[0].cost == Decimal("0")


async def test_hybrid_routing_local_first_falls_back_to_user_byok_when_ollama_down(
    tmp_path: Path,
) -> None:
    """When Ollama Local is offline, local_first falls back to User BYOK (still non-billable)."""
    user_id = uuid.uuid4()
    cfg = Settings(
        ai_user_vault_dir=str(tmp_path),
        ai_config_encryption_key="test-master-key-32-bytes-minimum-ok",
    )
    vault_file = UserAIVault.write_user_secret(
        user_id=user_id,
        api_key="sk-deepseek-user-key-9999",
        provider_code="deepseek",
        settings=cfg,
    )
    route_row = AIFeatureRoute(
        id=uuid.uuid4(),
        feature_code="resume_ats_analysis",
        display_name_vi="Phân tích CV",
        display_name_en="ATS Analysis",
        routing_tier="local_first",
        local_model="qwen2.5:7b",
        cloud_provider_code="google",
        cloud_model="gemini-2.5-flash",
        fallback_provider_code="openai",
        fallback_model="gpt-4.1-mini",
        timeout_seconds=45.0,
        is_enabled=True,
    )
    user_cfg = UserAIConfig(
        id=uuid.uuid4(),
        user_id=user_id,
        provider_code="deepseek",
        model_code="deepseek-chat",
        masked_key_preview="sk-de••••9999",
        vault_file_name=vault_file,
        is_enabled=True,
        prefer_local_ollama=True,
        last_verify_status="verified",
    )
    provider_row = AIProviderCatalog(
        id=uuid.uuid4(),
        code="deepseek",
        name="DeepSeek API",
        provider_type="cloud",
        protocol="openai_compatible",
        default_base_url="https://api.deepseek.com/v1",
        requires_api_key=True,
        models_json=[],
        is_enabled=True,
        sort_order=5,
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[route_row, user_cfg, None, provider_row])
    mock_db.add = MagicMock()
    mock_db.flush = AsyncMock()

    async def fake_dynamic_call(**kwargs):  # type: ignore[no-untyped-def]
        if kwargs["provider_code"] == "ollama":
            raise AIProviderError(AIProviderName.OLLAMA, "PROVIDER_NETWORK_ERROR", "offline")
        assert kwargs["provider_code"] == "deepseek"
        assert kwargs["api_key"] == "sk-deepseek-user-key-9999"
        return ProviderCallResult(
            provider=AIProviderName.OPENAI,
            model="deepseek-chat",
            raw_text='{"summary": "Analyzed via User BYOK DeepSeek"}',
            prompt_tokens=200,
            completion_tokens=100,
            latency_ms=650,
        )

    gateway = AIGatewayService(use_dynamic_routing=True)
    with (
        patch("app.modules.ai_gateway.service.get_settings", return_value=cfg),
        patch(
            "app.modules.ai_gateway.service.DynamicAIProvider.generate_json",
            new=AsyncMock(side_effect=fake_dynamic_call),
        ),
    ):
        res = await gateway.execute(
            mock_db,
            user_id=user_id,
            feature=AIFeature.RESUME_ATS_ANALYSIS,
            prompt_spec=_sample_prompt(),
            response_schema=_DummyOutput,
            billable=True,
        )

    assert res.model == "deepseek-chat"
    assert res.cost_usd == Decimal("0")
    assert res.fallback_used is True
    usage_logs = [
        call.args[0]
        for call in mock_db.add.call_args_list
        if isinstance(call.args[0], AIUsageLog)
    ]
    assert usage_logs[0].billable is False


@pytest.mark.parametrize(
    "bad_url,expected_code",
    [
        ("http://169.254.169.254/latest/meta-data", "SSRF_BLOCKED_HOST"),
        ("http://100.100.100.200/latest", "SSRF_BLOCKED_HOST"),
        ("http://metadata.google.internal", "SSRF_BLOCKED_HOST"),
        ("http://0.0.0.0:11434", "SSRF_BLOCKED_HOST"),
        ("http://169.254.10.20:11434", "SSRF_BLOCKED_IP"),
        ("file:///etc/passwd", "INVALID_OLLAMA_URL"),
        ("http://user:secret@localhost:11434", "INVALID_OLLAMA_URL"),
        ("http://localhost:11434?token=abc", "INVALID_OLLAMA_URL"),
        ("http://evil-remote.example.com:11434", "INSECURE_REMOTE_OLLAMA_HTTP"),
        ("http://8.8.8.8:11434", "INSECURE_REMOTE_OLLAMA_HTTP"),
    ],
)
def test_ollama_admin_ssrf_guard_blocks_unsafe_urls(bad_url: str, expected_code: str) -> None:
    """SSRF guard must reject cloud metadata, link-local, userinfo, and remote plain HTTP."""
    with pytest.raises(AppException) as exc_info:
        validate_ollama_base_url(bad_url)
    assert exc_info.value.code == expected_code


@pytest.mark.parametrize(
    "good_url,expected",
    [
        ("http://localhost:11434/", "http://localhost:11434"),
        ("http://127.0.0.1:11434", "http://127.0.0.1:11434"),
        ("http://host.docker.internal:11434", "http://host.docker.internal:11434"),
        ("http://192.168.1.50:11434", "http://192.168.1.50:11434"),
        ("https://ollama.internal.company.vn", "https://ollama.internal.company.vn"),
    ],
)
def test_ollama_admin_ssrf_guard_allows_safe_urls(good_url: str, expected: str) -> None:
    assert validate_ollama_base_url(good_url) == expected


def test_ollama_system_token_vault_encrypted_roundtrip(tmp_path: Path) -> None:
    """System Ollama proxy bearer token is encrypted in AES-256-GCM vault, never plaintext."""
    cfg = Settings(
        ai_user_vault_dir=str(tmp_path),
        ai_config_encryption_key="test-master-key-32-bytes-minimum-ok",
    )
    token = "ollama-proxy-bearer-secret-99887766"
    vault_file = UserAIVault.write_user_secret(
        user_id=_SYSTEM_OLLAMA_VAULT_UUID,
        api_key=token,
        provider_code="ollama",
        settings=cfg,
    )
    raw = (tmp_path / vault_file).read_text(encoding="utf-8")
    assert token not in raw
    assert OllamaAdminService.read_system_ollama_token(cfg) == token
