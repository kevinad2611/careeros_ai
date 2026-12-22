"""Unit tests for Phase 12 Stage 1: Vietnam 2-tier 34 provinces, legacy mapping & Haversine."""

from app.modules.location.seed_data import (
    VN_INDUSTRIAL_ZONES_SEED,
    VN_PROVINCES_34,
    VN_WARDS_SEED,
)
from app.modules.location.service import _normalize_search, haversine_km


def test_vn_34_provinces_resolution_202_2025_completeness() -> None:
    """Must contain exactly 34 provinces (6 central municipalities + 28 provinces)."""
    assert len(VN_PROVINCES_34) == 34
    codes = [p["code"] for p in VN_PROVINCES_34]
    assert len(set(codes)) == 34

    central_cities = [p for p in VN_PROVINCES_34 if p["unit_type"] == "thanh_pho_tw"]
    provinces = [p for p in VN_PROVINCES_34 if p["unit_type"] == "tinh"]
    assert len(central_cities) == 6
    assert len(provinces) == 28


def test_legacy_province_names_map_cleanly_to_new_34_provinces() -> None:
    """Searching old province names (e.g. Bình Dương, Long An, Bắc Giang) resolves cleanly."""
    by_code = {p["code"]: p for p in VN_PROVINCES_34}

    def match_province(query: str) -> list[str]:
        needle = _normalize_search(query)
        return [
            p["code"]
            for p in VN_PROVINCES_34
            if needle
            in _normalize_search(" ".join([p["name"], p["short_name"], *p["legacy_names"]]))
        ]

    assert "79" in match_province("Bình Dương")
    assert "79" in match_province("Ba Ria - Vung Tau")
    assert "72" in match_province("Long An")
    assert "27" in match_province("Bắc Giang")
    assert "75" in match_province("Bình Phước")
    assert by_code["79"]["short_name"] == "TP. Hồ Chí Minh"


def test_seed_wards_and_kcn_reference_valid_provinces_and_haversine_works() -> None:
    province_codes = {p["code"] for p in VN_PROVINCES_34}
    ward_codes = {w["code"] for w in VN_WARDS_SEED}
    for w in VN_WARDS_SEED:
        assert w["province_code"] in province_codes
        assert w["unit_type"] in {"phuong", "xa", "dac_khu"}
    for iz in VN_INDUSTRIAL_ZONES_SEED:
        assert iz["province_code"] in province_codes
        if iz["ward_code"]:
            assert iz["ward_code"] in ward_codes

    # KCN Bàu Bàng (11.2588, 106.6317) to KCN Mỹ Phước (11.1583, 106.5956) ~ 11.8 km
    dist = haversine_km(11.2588, 106.6317, 11.1583, 106.5956)
    assert 10.0 <= dist <= 14.0
