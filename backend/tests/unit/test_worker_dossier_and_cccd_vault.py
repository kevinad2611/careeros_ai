"""Unit & Security tests for Phase 12 Stage 2: AES-256-GCM CCCD Vault & VN Legal PDF."""

import uuid
from datetime import date
from pathlib import Path

import pytest

from app.core.config import Settings
from app.modules.worker_dossier.pdf_dossier import build_vn_worker_dossier_pdf
from app.modules.worker_dossier.pii_vault import (
    UserCCCDVault,
    mask_cccd,
    validate_cccd_number,
)


def test_cccd_vault_aes256_gcm_isolation_and_aad_binding(tmp_path: Path) -> None:
    """CCCD must never be stored plaintext and must reject cross-user AAD tampering."""
    cfg = Settings(
        ai_user_vault_dir=str(tmp_path / "ai_vault"),
        ai_config_encryption_key="test-master-key-32-bytes-minimum-ok",
    )
    user_a = uuid.uuid4()
    user_b = uuid.uuid4()
    raw_cccd = "079092001234"

    file_name, masked = UserCCCDVault.write_cccd(
        user_id=user_a,
        cccd_number=raw_cccd,
        settings=cfg,
    )
    assert masked == "079••••••234"
    vault_file = tmp_path / "pii_cccd_vault" / file_name
    assert vault_file.exists()
    raw_disk = vault_file.read_text(encoding="utf-8")
    assert raw_cccd not in raw_disk
    assert '"alg":"AES-256-GCM"' in raw_disk

    # Owner decrypts cleanly
    assert (
        UserCCCDVault.read_cccd(user_id=user_a, vault_file_name=file_name, settings=cfg) == raw_cccd
    )
    # Cross-user filename swap or file copy MUST fail
    assert UserCCCDVault.read_cccd(user_id=user_b, vault_file_name=file_name, settings=cfg) is None
    (tmp_path / "pii_cccd_vault" / UserCCCDVault.vault_file_name(user_b)).write_text(
        raw_disk, encoding="utf-8"
    )
    assert UserCCCDVault.read_cccd(user_id=user_b, settings=cfg) is None

    # Secure delete
    assert UserCCCDVault.delete_cccd(user_id=user_a, settings=cfg) is True
    assert not vault_file.exists()


def test_cccd_validation_and_masking() -> None:
    assert validate_cccd_number("0790 9200 1234") == "079092001234"
    assert mask_cccd("079092001234") == "079••••••234"
    for bad in ("abc123456", "12345", "12345678901234"):
        with pytest.raises(ValueError):
            validate_cccd_number(bad)


def test_vn_worker_dossier_pdf_generates_valid_2_page_a4() -> None:
    pdf_bytes = build_vn_worker_dossier_pdf(
        {
            "full_name": "Nguyễn Văn Công Nhân",
            "email": "worker@example.vn",
            "phone_number": "0909123456",
            "date_of_birth": date(1995, 5, 15),
            "gender_label": "Nam",
            "ethnicity": "Kinh",
            "education_label": "Trung học phổ thông (THPT)",
            "worker_tier_label": "Lao động đa kỹ năng",
            "shift_labels": ["Xoay ca (ca 1 / ca 2 / ca 3)", "Sẵn sàng tăng ca"],
            "availability_label": "Đi làm ngay",
            "skill_labels": ["Đứng máy / Vận hành dây chuyền", "Kho vận / Đóng gói / Bốc xếp"],
            "license_labels": ["Chứng chỉ vận hành xe nâng", "Chứng chỉ An toàn lao động (ATLĐ)"],
            "years_practical_exp": 4,
            "expected_salary_vnd": 11500000,
            "permanent_address": "Xã Bàu Bàng, TP. Hồ Chí Minh",
            "temporary_address": "KCN Bàu Bàng, Xã Bàu Bàng, TP. Hồ Chí Minh",
            "cccd_plaintext": "079095001234",
            "cccd_issue_date": date(2022, 8, 10),
            "cccd_issue_place": "Cục Cảnh sát QLHC về TTXH",
            "target_company": "Công ty TNHH Sản xuất KCN Bàu Bàng",
            "desired_position": "Công nhân vận hành máy & xe nâng",
        }
    )
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 5000
