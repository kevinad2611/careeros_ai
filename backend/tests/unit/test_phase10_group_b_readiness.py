from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import yaml
from httpx import AsyncClient


def test_b4_prometheus_alerts_yaml_defines_all_required_enterprise_rules() -> None:
    alerts_path = Path(__file__).resolve().parents[3] / "infra" / "prometheus" / "alerts.yml"
    assert alerts_path.exists(), f"Missing alerts file: {alerts_path}"

    parsed = yaml.safe_load(alerts_path.read_text(encoding="utf-8"))
    alert_names = {
        rule["alert"]
        for group in parsed.get("groups", [])
        for rule in group.get("rules", [])
        if "alert" in rule
    }
    required_alerts = {
        "CareerOSBackendDown",
        "CareerOSHighErrorRate",
        "CareerOSDatabaseUnavailable",
        "CareerOSRedisUnavailable",
        "CareerOSCeleryWorkerUnavailable",
        "CareerOSPaymentMismatchDetected",
        "CareerOSTranslationJobsFailed",
        "CareerOSAIGatewayFailureSpike",
    }
    missing = required_alerts - alert_names
    assert not missing, f"Missing required Prometheus alerts: {sorted(missing)}"


@pytest.mark.asyncio
async def test_b4_dependencies_health_returns_503_when_db_down(client: AsyncClient) -> None:
    fake_session = MagicMock()
    fake_session.__aenter__ = AsyncMock(side_effect=ConnectionRefusedError("DB down"))
    fake_session.__aexit__ = AsyncMock(return_value=False)

    fake_redis = MagicMock()
    fake_redis.ping = AsyncMock(return_value=True)
    fake_redis.aclose = AsyncMock()

    with (
        patch("app.main.async_session_factory", return_value=fake_session),
        patch("redis.asyncio.Redis.from_url", return_value=fake_redis),
    ):
        resp = await client.get("/api/v1/health/dependencies")
        assert resp.status_code == 503
        body = resp.json()["data"]
        assert body["status"] == "degraded"
        assert body["dependencies"]["database"] == "down"
        assert body["dependencies"]["redis"] == "up"
