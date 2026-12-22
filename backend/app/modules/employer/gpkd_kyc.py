"""Phase 12 Stage 8: Automated Vietnam Business License (GPKD / ERC) OCR & Cross-Match eKYC.

Security & Integrity invariants:
- Magic-byte file validation (PDF, JPEG, PNG, WebP only; <= 10 MB).
- Private server-side storage under backend/var/employer_kyc_docs/ (never publicly served).
- Zero fabricated OCR output: uses real pypdf text extraction + Gemini Vision Multimodal OCR
  for scans/photos; if unreadable, keeps kyc_status='pending' with clear remediation guidance.
- Auto-verification requires ALL 3 core legal fields to match:
  1. Mã số thuế (100% exact digit match)
  2. Tên pháp lý Doanh nghiệp (>= 80% normalized token overlap)
  3. Người đại diện theo pháp luật (>= 80% normalized token overlap)
"""

import base64
import io
import json
import re
import unicodedata
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
from fastapi import status
from pypdf import PdfReader
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.employer.models import EmployerAccount
from app.modules.location.service import LocationService

MAX_GPKD_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
GPKD_STORAGE_DIR = Path(__file__).resolve().parents[3] / "var" / "employer_kyc_docs"

_MIME_SIGNATURES: list[tuple[bytes, str, str]] = [
    (b"%PDF-", "application/pdf", ".pdf"),
    (b"\xff\xd8\xff", "image/jpeg", ".jpg"),
    (b"\x89PNG\r\n\x1a\n", "image/png", ".png"),
]


def detect_gpkd_mime(file_name: str, data: bytes) -> tuple[str, str]:
    if not data:
        raise AppException(
            code="EMPTY_GPKD_FILE",
            message="Tệp Giấy phép kinh doanh bị rỗng. Vui lòng chọn tệp hợp lệ.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    if len(data) > MAX_GPKD_SIZE_BYTES:
        raise AppException(
            code="GPKD_FILE_TOO_LARGE",
            message="Tệp Giấy phép kinh doanh vượt quá giới hạn 10 MB.",
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        )
    for sig, mime, ext in _MIME_SIGNATURES:
        if data.startswith(sig):
            return mime, ext
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp", ".webp"
    raise AppException(
        code="UNSUPPORTED_GPKD_FORMAT",
        message="Chỉ hỗ trợ bản scan Giấy phép kinh doanh định dạng PDF, JPG, PNG hoặc WebP.",
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )


def normalize_vi_text(value: str | None) -> str:
    """Strip Vietnamese diacritics, punctuation, and collapse whitespace for fair matching."""
    if not value:
        return ""
    s = value.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^a-zA-Z0-9\s]", " ", s).lower()
    return re.sub(r"\s+", " ", s).strip()


def normalize_tax_digits(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"[^0-9]", "", value)


def _token_overlap_ratio(declared: str | None, extracted: str | None) -> float:
    d_tokens = set(normalize_vi_text(declared).split())
    e_tokens = set(normalize_vi_text(extracted).split())
    if not d_tokens or not e_tokens:
        return 0.0
    common = d_tokens & e_tokens
    return len(common) / max(len(d_tokens), 1)


def _extract_fields_from_plain_text(raw_text: str) -> dict[str, str | None]:
    """Deterministic regex extractor for digital Vietnam GPKD / ERC PDF text."""
    text = re.sub(r"[ \t]+", " ", raw_text)
    out: dict[str, str | None] = {
        "tax_code": None,
        "company_name": None,
        "legal_representative": None,
        "address": None,
        "business_sector": None,
    }

    # 1. Tax code / Enterprise ID (10 or 10-3 digits)
    m_tax = re.search(
        r"(?:mã\s*số\s*(?:doanh\s*nghiệp|thuế)|msdn|mst)\s*[:\-]?\s*([0-9]{10}(?:-[0-9]{3})?)",
        text,
        re.IGNORECASE,
    )
    if m_tax:
        out["tax_code"] = m_tax.group(1).strip()
    else:
        m_any_tax = re.search(r"\b([0-9]{10}(?:-[0-9]{3})?)\b", text)
        if m_any_tax:
            out["tax_code"] = m_any_tax.group(1).strip()

    # 2. Company name
    m_comp = re.search(
        r"(?:tên\s*công\s*ty\s*(?:viết\s*bằng\s*tiếng\s*việt)?|tên\s*doanh\s*nghiệp)"
        r"\s*[:\-]?\s*([^\n\r]{4,200})",
        text,
        re.IGNORECASE,
    )
    if m_comp:
        out["company_name"] = m_comp.group(1).strip(" :-")
    else:
        m_comp2 = re.search(
            r"(CÔNG\s+TY\s+(?:TNHH|CỔ\s+PHẦN|TRÁCH\s+NHIỆM\s+HỮU\s+HẠN)[^\n\r]{2,150})",
            text,
            re.IGNORECASE,
        )
        if m_comp2:
            out["company_name"] = m_comp2.group(1).strip(" :-")

    # 3. Legal representative
    m_rep = re.search(
        r"(?:người\s*đại\s*diện\s*(?:theo\s*)?pháp\s*luật|họ\s*và\s*tên)\s*[:\-]?\s*([^\n\r]{3,120})",
        text,
        re.IGNORECASE,
    )
    if m_rep:
        cand_rep = re.split(r"(?:chức\s*danh|giới\s*tính|sinh\s*ngày)", m_rep.group(1), flags=re.I)[
            0
        ]
        out["legal_representative"] = cand_rep.strip(" :,-")

    # 4. Address
    m_addr = re.search(
        r"(?:địa\s*chỉ\s*trụ\s*sở\s*chính|địa\s*chỉ)\s*[:\-]?\s*([^\n\r]{8,250})",
        text,
        re.IGNORECASE,
    )
    if m_addr:
        out["address"] = m_addr.group(1).strip(" :-")

    # 5. Business sector
    m_sec = re.search(
        r"(?:ngành,?\s*nghề\s*kinh\s*doanh|lĩnh\s*vực\s*hoạt\s*động)\s*[:\-]?\s*([^\n\r]{4,200})",
        text,
        re.IGNORECASE,
    )
    if m_sec:
        out["business_sector"] = m_sec.group(1).strip(" :-")

    return out


async def _extract_via_gemini_vision(
    data: bytes,
    mime_type: str,
) -> dict[str, Any] | None:
    """Use Gemini Multimodal Vision API to extract structured Vietnam GPKD / Branch ERC fields."""
    settings = get_settings()
    api_key = (settings.gemini_api_key or "").strip()
    if not api_key:
        return None

    candidate_models = []
    for m in (
        (getattr(settings, "gemini_model_primary", "") or "").strip(),
        "gemini-2.5-flash",
        "gemini-2.0-flash",
    ):
        if m and m not in candidate_models:
            candidate_models.append(m)

    prompt = (
        "Bạn là hệ thống OCR eKYC doanh nghiệp Việt Nam. Hãy đọc bản scan/ảnh chụp "
        "Giấy chứng nhận ĐKDN (GPKD/ĐKKD) hoặc Giấy chứng nhận đăng ký hoạt động chi nhánh "
        "và trích xuất CHÍNH XÁC các trường sau thành JSON thuần (không markdown):\n"
        '{"tax_code": "Mã số doanh nghiệp/chi nhánh (10 số hoặc 10 số-XXX) hoặc null", '
        '"company_name": "Tên công ty hoặc Tên chi nhánh viết bằng tiếng Việt hoặc null", '
        '"legal_representative": "Họ tên người đại diện pháp luật hoặc người đứng đầu hoặc null", '
        '"address": "Địa chỉ trụ sở chính hoặc địa chỉ chi nhánh hoặc null", '
        '"business_sector": "Ngành nghề kinh doanh chính (tóm tắt) hoặc null", '
        '"is_valid_gpkd_document": true/false}\n'
        "Tuyệt đối không tự bịa thông tin nếu tài liệu mờ hoặc không phải GPKD/ĐKDN/ĐK chi nhánh."
    )
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": mime_type,
                            "data": base64.b64encode(data).decode("ascii"),
                        }
                    },
                ]
            }
        ],
        "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
    }
    async with httpx.AsyncClient(timeout=25.0) as client:
        for model in candidate_models:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                f"?key={api_key}"
            )
            try:
                resp = await client.post(url, json=payload)
                if resp.status_code != 200:
                    continue
                body = resp.json()
                text_out = (
                    body.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                text_out = re.sub(r"^```(?:json)?\s*|\s*```$", "", text_out, flags=re.S).strip()
                parsed = json.loads(text_out)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                continue
    return None


async def extract_gpkd_document(
    file_name: str,
    data: bytes,
    mime_type: str,
) -> dict[str, Any]:
    """Extract GPKD fields using pypdf text first, falling back to Gemini Vision OCR."""
    extracted: dict[str, Any] = {
        "tax_code": None,
        "company_name": None,
        "legal_representative": None,
        "address": None,
        "business_sector": None,
        "extraction_engine": "none",
        "is_valid_gpkd_document": True,
    }

    if mime_type == "application/pdf":
        try:
            reader = PdfReader(io.BytesIO(data))
            pdf_text = "\n".join((p.extract_text() or "").strip() for p in reader.pages).strip()
            if len(pdf_text) >= 40:
                parsed = _extract_fields_from_plain_text(pdf_text)
                extracted.update(parsed)
                extracted["extraction_engine"] = "pypdf_text"
        except Exception:
            pass

    # If image OR scanned PDF missing core fields -> run Gemini Vision OCR
    missing_core = not (
        extracted.get("tax_code")
        and extracted.get("company_name")
        and extracted.get("legal_representative")
    )
    if missing_core:
        vision_res = await _extract_via_gemini_vision(data, mime_type)
        if vision_res:
            for key in (
                "tax_code",
                "company_name",
                "legal_representative",
                "address",
                "business_sector",
            ):
                if vision_res.get(key) and not extracted.get(key):
                    extracted[key] = str(vision_res[key]).strip()
            if "is_valid_gpkd_document" in vision_res:
                extracted["is_valid_gpkd_document"] = bool(vision_res["is_valid_gpkd_document"])
            extracted["extraction_engine"] = (
                "pypdf+gemini_vision"
                if extracted["extraction_engine"] == "pypdf_text"
                else "gemini_vision"
            )

    extracted["file_name"] = file_name
    extracted["extracted_at"] = datetime.now(UTC).isoformat()
    return extracted


def cross_match_gpkd(
    *,
    declared: dict[str, str | None],
    extracted: dict[str, Any],
) -> dict[str, Any]:
    """Deterministically compare declared company profile vs GPKD extracted fields."""
    fields: list[dict[str, Any]] = []

    # 1. Mã số thuế (REQUIRED — 100% exact digit match)
    d_tax = normalize_tax_digits(declared.get("tax_code"))
    e_tax = normalize_tax_digits(extracted.get("tax_code"))
    tax_ok = bool(d_tax and e_tax and d_tax == e_tax)
    fields.append(
        {
            "field": "tax_code",
            "label_vi": "Mã số thuế (MST)",
            "required": True,
            "declared": declared.get("tax_code") or "",
            "extracted": extracted.get("tax_code") or "",
            "matched": tax_ok,
            "reason_vi": (
                "Khớp chính xác 100% với GPKD."
                if tax_ok
                else (
                    "Không đọc được Mã số thuế trên bản scan GPKD."
                    if not e_tax
                    else (
                        f"Sai lệch MST: kê khai '{declared.get('tax_code')}' "
                        f"≠ GPKD '{extracted.get('tax_code')}'."
                    )
                )
            ),
        }
    )

    # 2. Tên pháp lý Doanh nghiệp (REQUIRED — >= 80% token overlap)
    comp_ratio = _token_overlap_ratio(declared.get("company_name"), extracted.get("company_name"))
    comp_ok = comp_ratio >= 0.80
    fields.append(
        {
            "field": "company_name",
            "label_vi": "Tên pháp lý Doanh nghiệp",
            "required": True,
            "declared": declared.get("company_name") or "",
            "extracted": extracted.get("company_name") or "",
            "matched": comp_ok,
            "reason_vi": (
                f"Khớp tên doanh nghiệp ({round(comp_ratio * 100)}%)."
                if comp_ok
                else (
                    "Không trích xuất được Tên doanh nghiệp từ GPKD."
                    if not extracted.get("company_name")
                    else (
                        "Tên công ty kê khai chưa khớp với Giấy phép kinh doanh. "
                        "Vui lòng cập nhật đúng tên pháp lý."
                    )
                )
            ),
        }
    )

    # 3. Người đại diện theo pháp luật (REQUIRED — >= 80% token overlap)
    rep_ratio = _token_overlap_ratio(
        declared.get("legal_representative"), extracted.get("legal_representative")
    )
    rep_ok = rep_ratio >= 0.80
    fields.append(
        {
            "field": "legal_representative",
            "label_vi": "Người đại diện theo pháp luật",
            "required": True,
            "declared": declared.get("legal_representative") or "",
            "extracted": extracted.get("legal_representative") or "",
            "matched": rep_ok,
            "reason_vi": (
                f"Khớp Người đại diện pháp lý ({round(rep_ratio * 100)}%)."
                if rep_ok
                else (
                    "Chưa nhập hoặc không đọc được Người đại diện pháp luật trên GPKD."
                    if not declared.get("legal_representative")
                    or not extracted.get("legal_representative")
                    else "Họ tên Người đại diện pháp luật kê khai chưa khớp với GPKD."
                )
            ),
        }
    )

    # 4. Địa chỉ trụ sở (Advisory — >= 40% overlap due to 2-tier address reform 01/07/2025)
    addr_ratio = _token_overlap_ratio(declared.get("address"), extracted.get("address"))
    addr_ok = addr_ratio >= 0.40 or not extracted.get("address")
    fields.append(
        {
            "field": "address",
            "label_vi": "Địa chỉ trụ sở doanh nghiệp",
            "required": False,
            "declared": declared.get("address") or "",
            "extracted": extracted.get("address") or "",
            "matched": addr_ok,
            "reason_vi": (
                "Địa chỉ phù hợp với trụ sở trên GPKD."
                if addr_ok
                else (
                    "Địa chỉ kê khai có khác biệt so với GPKD "
                    "(có thể do đổi địa giới 2 cấp 01/07/2025 — nên kiểm tra lại)."
                )
            ),
        }
    )

    # 5. Lĩnh vực hoạt động (Advisory)
    sec_declared = (declared.get("business_sector") or "").strip()
    fields.append(
        {
            "field": "business_sector",
            "label_vi": "Lĩnh vực hoạt động",
            "required": False,
            "declared": sec_declared,
            "extracted": extracted.get("business_sector") or "",
            "matched": bool(sec_declared),
            "reason_vi": (
                "Đã kê khai lĩnh vực hoạt động."
                if sec_declared
                else "Vui lòng bổ sung lĩnh vực hoạt động chính của doanh nghiệp."
            ),
        }
    )

    required_fields = [f for f in fields if f["required"]]
    mismatched_required = [f["label_vi"] for f in required_fields if not f["matched"]]
    is_valid_doc = bool(extracted.get("is_valid_gpkd_document", True))
    auto_verified = is_valid_doc and len(mismatched_required) == 0

    return {
        "auto_verified": auto_verified,
        "matched_required_count": sum(1 for f in required_fields if f["matched"]),
        "total_required_count": len(required_fields),
        "mismatched_fields": mismatched_required,
        "extraction_engine": extracted.get("extraction_engine", "none"),
        "checked_at": datetime.now(UTC).isoformat(),
        "fields": fields,
        "summary_vi": (
            "Đối chiếu Giấy phép kinh doanh thành công 100%! "
            "Tài khoản doanh nghiệp đã được tự động xác thực danh tính."
            if auto_verified
            else (
                "Tệp tải lên không giống Giấy phép kinh doanh hợp lệ. "
                "Vui lòng tải bản scan/ảnh chụp GPKD rõ nét."
                if not is_valid_doc
                else (
                    "Thông tin kê khai chưa khớp với GPKD ở các mục: "
                    f"{', '.join(mismatched_required)}. "
                    "Vui lòng cập nhật lại hồ sơ công ty cho khớp rồi bấm Đối chiếu lại."
                )
            )
        ),
    }


class EmployerGpkdKycService:
    @staticmethod
    async def _build_declared_dict(db: AsyncSession, emp: EmployerAccount) -> dict[str, str | None]:
        loc_summary = await LocationService.format_address_summary(
            db,
            province_code=emp.province_code,
            ward_code=emp.ward_code,
            industrial_zone_code=emp.industrial_zone_code,
        )
        full_addr = (
            f"{emp.street_address}, {loc_summary}"
            if emp.street_address and loc_summary
            else (loc_summary or emp.street_address or "")
        )
        return {
            "tax_code": emp.tax_code,
            "company_name": emp.company_name,
            "legal_representative": emp.legal_representative,
            "address": full_addr,
            "business_sector": emp.business_sector,
        }

    @classmethod
    async def upload_and_verify_gpkd(
        cls,
        db: AsyncSession,
        user: User,
        emp: EmployerAccount,
        *,
        file_name: str,
        data: bytes,
    ) -> dict[str, Any]:
        if not emp.company_name or not emp.tax_code or not emp.legal_representative:
            raise AppException(
                code="COMPANY_PROFILE_INCOMPLETE",
                message=(
                    "Vui lòng điền và lưu đầy đủ Tên công ty, Mã số thuế và Người đại diện "
                    "theo pháp luật ở Bước 2 trước khi tải Giấy phép kinh doanh."
                ),
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        mime_type, ext = detect_gpkd_mime(file_name, data)

        # Save private copy in isolated server directory
        emp_dir = GPKD_STORAGE_DIR / str(emp.id)
        emp_dir.mkdir(parents=True, exist_ok=True)
        stored_name = f"gpkd_{uuid.uuid4().hex[:12]}{ext}"
        stored_path = emp_dir / stored_name
        stored_path.write_bytes(data)

        extracted = await extract_gpkd_document(file_name, data, mime_type)
        declared = await cls._build_declared_dict(db, emp)
        report = cross_match_gpkd(declared=declared, extracted=extracted)

        now = datetime.now(UTC)
        emp.gpkd_file_name = file_name[:255]
        emp.gpkd_object_key = f"employer_kyc_docs/{emp.id}/{stored_name}"
        emp.kyc_ocr_result = extracted
        emp.kyc_match_report = report

        if report["auto_verified"]:
            emp.kyc_status = "verified"
            emp.kyc_verification_method = "auto_gpkd_ocr"
            emp.verified_at = now
            emp.kyc_notes = report["summary_vi"][:500]
        else:
            emp.kyc_status = "pending"
            emp.kyc_verification_method = "gpkd_mismatch"
            emp.kyc_notes = report["summary_vi"][:500]

        emp.updated_at = now
        await AuditService.log_event(
            db,
            action="employer.kyc.gpkd_uploaded",
            resource_type="employer_account",
            user_id=user.id,
            resource_id=emp.id,
            metadata={
                "auto_verified": report["auto_verified"],
                "mismatched_fields": report["mismatched_fields"],
                "extraction_engine": report["extraction_engine"],
            },
        )
        await db.commit()
        return {
            "kyc_status": emp.kyc_status,
            "kyc_verification_method": emp.kyc_verification_method,
            "gpkd_file_name": emp.gpkd_file_name,
            "ocr_result": extracted,
            "match_report": report,
        }

    @classmethod
    async def reverify_against_uploaded_gpkd(
        cls,
        db: AsyncSession,
        user: User,
        emp: EmployerAccount,
    ) -> dict[str, Any]:
        if not emp.kyc_ocr_result:
            raise AppException(
                code="GPKD_NOT_UPLOADED",
                message="Chưa có bản scan Giấy phép kinh doanh. Vui lòng tải GPKD lên trước.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        declared = await cls._build_declared_dict(db, emp)
        report = cross_match_gpkd(declared=declared, extracted=emp.kyc_ocr_result)
        now = datetime.now(UTC)
        emp.kyc_match_report = report

        if report["auto_verified"]:
            emp.kyc_status = "verified"
            emp.kyc_verification_method = "auto_gpkd_ocr"
            emp.verified_at = now
            emp.kyc_notes = report["summary_vi"][:500]
        else:
            emp.kyc_status = "pending"
            emp.kyc_verification_method = "gpkd_mismatch"
            emp.kyc_notes = report["summary_vi"][:500]

        emp.updated_at = now
        await AuditService.log_event(
            db,
            action="employer.kyc.gpkd_reverified",
            resource_type="employer_account",
            user_id=user.id,
            resource_id=emp.id,
            metadata={
                "auto_verified": report["auto_verified"],
                "mismatched_fields": report["mismatched_fields"],
            },
        )
        await db.commit()
        return {
            "kyc_status": emp.kyc_status,
            "kyc_verification_method": emp.kyc_verification_method,
            "gpkd_file_name": emp.gpkd_file_name,
            "ocr_result": emp.kyc_ocr_result,
            "match_report": report,
        }
