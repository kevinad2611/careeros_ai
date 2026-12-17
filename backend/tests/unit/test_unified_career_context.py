from app.modules.career_domain.context_service import (
    infer_career_levels,
    normalize_market_region,
    resolve_learning_partners,
)


def test_normalize_market_region_extracts_clean_cities_from_company_address() -> None:
    raw = "Công ty TNHH ECCO (VIỆT NAM), KCN Bàu Bàng, Bàu Bàng, Bình Dương, TP. Hồ Chí Minh"
    assert normalize_market_region(raw) == "TP. Hồ Chí Minh / Bình Dương"
    assert normalize_market_region("Quận Cầu Giấy, Hà Nội") == "Hà Nội"
    assert normalize_market_region(None) == "TP. Hồ Chí Minh"


def test_infer_career_levels_respects_director_manager_and_explicit_level() -> None:
    assert infer_career_levels(
        job_level_code=None,
        target_role="Giám đốc IT",
        current_role="Chuyên viên Công nghệ Thông tin",
    ) == ("director", "manager", "Director")
    assert infer_career_levels(
        job_level_code="senior",
        target_role="IT Manager",
        current_role="DevOps",
    ) == ("senior", "senior", "Senior")
    assert infer_career_levels(
        job_level_code=None,
        target_role="Junior Accountant",
        current_role="Sinh viên mới tốt nghiệp",
    ) == ("junior", "junior", "Junior")


def test_resolve_learning_partners_adapts_by_industry_group() -> None:
    tech = resolve_learning_partners("tech-data")
    assert "AWS Skill Builder" in tech
    health = resolve_learning_partners("healthcare-life-sciences")
    assert "AWS Skill Builder" not in health
    assert any("Health" in p or "WHO" in p or "CME" in p for p in health)
    finance = resolve_learning_partners("finance-accounting")
    assert "AWS Skill Builder" not in finance
    assert any("ACCA" in p or "CFA" in p for p in finance)
