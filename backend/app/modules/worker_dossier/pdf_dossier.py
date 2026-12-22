"""Vietnamese Labor Contract Ready PDF Generator (Đơn xin việc + Sơ yếu lý lịch chuẩn 2 cấp).

Compliant with:
- Bộ luật Lao động 2019 (Điều 17 & Điều 21)
- Nghị quyết 202/2025/QH15 (Địa giới hành chính 2 cấp: Tỉnh/Thành -> Xã/Phường/Đặc khu)
"""

from datetime import date
from pathlib import Path
from typing import Any

from fpdf import FPDF

_FONT_REGULAR_CANDIDATES = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
)
_FONT_BOLD_CANDIDATES = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    Path("C:/Windows/Fonts/arialbd.ttf"),
    Path("C:/Windows/Fonts/segoeuib.ttf"),
)


def _setup_unicode_font(pdf: FPDF) -> str:
    reg = next((p for p in _FONT_REGULAR_CANDIDATES if p.exists()), None)
    bold = next((p for p in _FONT_BOLD_CANDIDATES if p.exists()), None)
    if reg is not None:
        pdf.add_font("VNFont", "", str(reg))
        pdf.add_font("VNFont", "B", str(bold or reg))
        return "VNFont"
    return "Helvetica"


def _fmt_date(d: date | None) -> str:
    return d.strftime("%d/%m/%Y") if d else "......../......../............"


def _fmt_vnd(amount: int | None) -> str:
    if not amount:
        return "Thỏa thuận theo năng lực & quy định pháp luật"
    return f"{amount:,} VNĐ/tháng".replace(",", ".")


def _mc(pdf: FPDF, h: float, text: str) -> None:
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, h, text, new_x="LMARGIN", new_y="NEXT")


def build_vn_worker_dossier_pdf(payload: dict[str, Any]) -> bytes:
    """Render a 2-page A4 PDF: Page 1 = Đơn xin việc, Page 2 = Sơ yếu lý lịch tự thuật."""
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(18, 16, 18)
    font = _setup_unicode_font(pdf)

    today = date.today()
    today_str = f"ngày {today.day:02d} tháng {today.month:02d} năm {today.year}"
    full_name = payload.get("full_name") or "........................................"
    target_company = payload.get("target_company") or "Ban Giám đốc / Phòng Nhân sự Quý Công ty"
    desired_position = (
        payload.get("desired_position")
        or payload.get("current_role")
        or "Vị trí lao động / công nhân phù hợp"
    )
    permanent_addr = payload.get("permanent_address") or "Chưa cập nhật"
    temporary_addr = payload.get("temporary_address") or permanent_addr
    cccd_display = payload.get("cccd_plaintext") or "...................................."
    cccd_issue_date = _fmt_date(payload.get("cccd_issue_date"))
    cccd_issue_place = payload.get("cccd_issue_place") or "Cục Cảnh sát QLHC về TTXH"
    phone = payload.get("phone_number") or "...................................."
    email = payload.get("email") or "...................................."
    dob = _fmt_date(payload.get("date_of_birth"))
    gender = payload.get("gender_label") or "........"
    ethnicity = payload.get("ethnicity") or "Kinh"
    education = payload.get("education_label") or "Trung học phổ thông"
    tier_label = payload.get("worker_tier_label") or "Lao động phổ thông"
    shifts_str = ", ".join(payload.get("shift_labels") or []) or "Linh hoạt theo sắp xếp"
    avail_label = payload.get("availability_label") or "Có thể đi làm ngay"
    skills_str = (
        ", ".join(payload.get("skill_labels") or []) or "Sẵn sàng học việc và tuân thủ quy trình"
    )
    certs_str = (
        ", ".join(payload.get("license_labels") or []) or "Không yêu cầu / Bổ sung khi nhận việc"
    )
    health_note = payload.get("health_status_note") or "Đủ sức khỏe làm việc theo quy định"
    years_exp = int(payload.get("years_practical_exp") or 0)
    salary_str = _fmt_vnd(payload.get("expected_salary_vnd"))
    desired_note = payload.get("desired_job_note") or ""
    experiences: list[dict[str, Any]] = payload.get("experiences") or []

    # ═══════════════════════════════════════════════════════════════
    # PAGE 1: ĐƠN XIN VIỆC (Standard Vietnam Administrative Format)
    # ═══════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_font(font, "B", 11)
    pdf.cell(0, 5.5, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "B", 10.5)
    pdf.cell(0, 5.5, "Độc lập - Tự do - Hạnh phúc", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 10)
    pdf.cell(0, 4, "-------------------------", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font(font, "B", 15)
    pdf.cell(0, 8, "ĐƠN XIN VIỆC", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font(font, "B", 10.5)
    _mc(pdf, 6, f"Kính gửi: {target_company}")
    pdf.ln(2)

    pdf.set_font(font, "", 10)
    lines = [
        f"Tôi tên là: {full_name.upper()}   |   Giới tính: {gender}   |   Ngày sinh: {dob}",
        f"Số CCCD/Thẻ căn cước: {cccd_display}   |   Ngày cấp: {cccd_issue_date}",
        f"Nơi cấp: {cccd_issue_place}",
        f"Điện thoại liên hệ: {phone}   |   Email: {email}",
        f"Nơi ở thường trú (Địa giới 2 cấp): {permanent_addr}",
        f"Địa chỉ tạm trú / Nơi ở hiện tại: {temporary_addr}",
        f"Phân nhóm lao động: {tier_label}   |   Trình độ văn hóa: {education}",
    ]
    for line in lines:
        _mc(pdf, 5.8, line)

    pdf.ln(3)
    _mc(
        pdf,
        5.8,
        f"Qua tìm hiểu nhu cầu tuyển dụng của Quý Công ty, tôi viết đơn này bày tỏ nguyện vọng "
        f"được ứng tuyển vào vị trí: {desired_position}.",
    )
    pdf.ln(2)

    pdf.set_font(font, "B", 10)
    pdf.cell(0, 6, "Năng lực thực tế & Điều kiện làm việc:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 10)
    _mc(pdf, 5.8, f"- Kinh nghiệm làm việc thực tế: {years_exp} năm.")
    _mc(pdf, 5.8, f"- Kỹ năng thực hành: {skills_str}.")
    _mc(pdf, 5.8, f"- Bằng lái & Chứng chỉ nghề: {certs_str}.")
    _mc(pdf, 5.8, f"- Khả năng làm ca: {shifts_str}   |   Thời điểm đi làm: {avail_label}.")
    _mc(pdf, 5.8, f"- Mức thu nhập kỳ vọng: {salary_str}.")
    if desired_note:
        _mc(pdf, 5.8, f"- Nguyện vọng thêm: {desired_note}")

    pdf.ln(3)
    _mc(
        pdf,
        5.8,
        "Tôi xin cam đoan các thông tin kê khai trên là hoàn toàn đúng sự thật. Nếu được Quý "
        "Công ty tiếp nhận, tôi cam kết chấp hành nghiêm nội quy lao động, quy định an toàn "
        "lao động và hoàn thành tốt công việc được giao.",
    )
    pdf.ln(5)

    pdf.set_font(font, "", 10)
    pdf.cell(0, 5.5, f"..................., {today_str}", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "B", 10)
    pdf.cell(0, 6, "Người làm đơn", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 9)
    pdf.cell(0, 5, "(Ký và ghi rõ họ tên)", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(14)
    pdf.set_font(font, "B", 10)
    pdf.cell(0, 6, full_name, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)
    pdf.set_font(font, "", 8)
    pdf.set_text_color(95, 95, 105)
    _mc(
        pdf,
        4.3,
        "Lưu ý pháp lý (Bộ luật Lao động 2019 - Điều 17 & Điều 21): Hồ sơ này là căn cứ thông tin "
        "ban đầu phục vụ phỏng vấn và giao kết Hợp đồng lao động. Doanh nghiệp không được giữ bản "
        "chính giấy tờ tùy thân/văn bằng và không thu phí giữ chỗ trước khi nhận việc.",
    )
    pdf.set_text_color(0, 0, 0)

    # ═══════════════════════════════════════════════════════════════
    # PAGE 2: SƠ YẾU LÝ LỊCH TỰ THUẬT (Labor Contract Foundation)
    # ═══════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_font(font, "B", 11)
    pdf.cell(0, 5.5, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "B", 10.5)
    pdf.cell(0, 5.5, "Độc lập - Tự do - Hạnh phúc", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font(font, "B", 14)
    pdf.cell(0, 8, "SƠ YẾU LÝ LỊCH TỰ THUẬT", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 9.5)
    pdf.cell(
        0,
        5,
        "(Thông tin chuẩn căn cứ giao kết Hợp đồng lao động theo Điều 21 Bộ luật Lao động 2019)",
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(4)

    pdf.set_font(font, "B", 10.5)
    pdf.cell(0, 6.5, "I. THÔNG TIN BẢN THÂN", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 10)
    bio_rows = [
        f"1. Họ và tên khai sinh: {full_name.upper()}",
        f"2. Ngày, tháng, năm sinh: {dob}   |   Giới tính: {gender}   |   Dân tộc: {ethnicity}",
        f"3. Số CCCD / Thẻ căn cước: {cccd_display}",
        f"   Ngày cấp: {cccd_issue_date}   |   Nơi cấp: {cccd_issue_place}",
        f"4. Nơi đăng ký thường trú (2 cấp): {permanent_addr}",
        f"5. Nơi ở hiện tại / Tạm trú: {temporary_addr}",
        f"6. Số điện thoại: {phone}   |   Email: {email}",
        f"7. Trình độ văn hóa: {education}   |   Nhóm lao động: {tier_label}",
        f"8. Tình trạng sức khỏe: {health_note}",
        f"9. Bằng lái / Chứng chỉ nghề: {certs_str}",
    ]
    for r in bio_rows:
        _mc(pdf, 5.8, r)

    pdf.ln(3)
    pdf.set_font(font, "B", 10.5)
    pdf.cell(0, 6.5, "II. QUÁ TRÌNH LÀM VIỆC & TAY NGHỀ THỰC TẾ", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 10)
    if experiences:
        for exp in experiences[:6]:
            period = f"{exp.get('start_date', '')} - {exp.get('end_date') or 'Hiện tại'}"
            _mc(
                pdf,
                5.6,
                f"- [{period}] {exp.get('position', '')} tại {exp.get('company', '')}",
            )
    else:
        _mc(
            pdf,
            5.8,
            f"- Tổng số năm kinh nghiệm thực tế: {years_exp} năm. Kỹ năng: {skills_str}.",
        )

    pdf.ln(4)
    pdf.set_font(font, "B", 10.5)
    pdf.cell(0, 6.5, "III. CAM ĐOAN CỦA NGƯỜI KHAI", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 10)
    _mc(
        pdf,
        5.8,
        "Tôi xin cam đoan lời khai trên là đúng sự thật và hoàn toàn chịu trách nhiệm trước "
        "pháp luật về nội dung đã kê khai.",
    )
    pdf.ln(6)

    # 2-column signature block: Left = UBND Xã/Phường/Đặc khu (2-tier), Right = Người khai
    y_sig = pdf.get_y()
    pdf.set_xy(18, y_sig)
    pdf.set_font(font, "B", 9.5)
    pdf.multi_cell(
        82,
        5,
        "XÁC NHẬN CỦA UBND XÃ / PHƯỜNG / ĐẶC KHU\n(Trường hợp doanh nghiệp yêu cầu chứng thực)",
        align="C",
    )
    pdf.set_xy(110, y_sig)
    pdf.set_font(font, "", 9.5)
    pdf.multi_cell(82, 5, f"..................., {today_str}\nNgười khai ký tên", align="C")

    return bytes(pdf.output())
