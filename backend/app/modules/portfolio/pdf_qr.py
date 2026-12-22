import io
import unicodedata
from collections.abc import Sequence
from pathlib import Path

import qrcode
from fpdf import FPDF

from app.core.i18n import OutputLanguage
from app.modules.portfolio.schemas import (
    LocalizedPortfolioCertification,
    LocalizedPortfolioEducation,
    LocalizedPortfolioExperience,
    PortfolioContentLLMOutput,
)
from app.modules.profile.schemas import CertificationItem, EducationItem, ExperienceItem

_PDF_LABELS: dict[OutputLanguage, dict[str, str]] = {
    OutputLanguage.VI: {
        "portfolio": "Hồ sơ trực tuyến",
        "template": "Mẫu giao diện",
        "location": "Địa điểm",
        "industry": "Chuyên ngành",
        "about": "Giới thiệu",
        "core_skills": "Kỹ năng cốt lõi",
        "projects": "Dự án & Thành tựu nổi bật",
        "impact": "Tác động",
        "experience": "Kinh nghiệm làm việc",
        "education": "Học vấn",
        "present": "Hiện tại",
        "certifications": "Chứng chỉ chuyên môn",
    },
    OutputLanguage.EN: {
        "portfolio": "Online Portfolio",
        "template": "Template",
        "location": "Location",
        "industry": "Specialization",
        "about": "About",
        "core_skills": "Core Skills",
        "projects": "Featured Projects & Achievements",
        "impact": "Impact",
        "experience": "Work Experience",
        "education": "Education",
        "present": "Present",
        "certifications": "Certifications",
    },
}

_TEMPLATE_LABELS: dict[OutputLanguage, dict[str, str]] = {
    OutputLanguage.VI: {
        "it_professional": "Chuyên gia CNTT",
        "data_analyst": "Chuyên viên Phân tích Dữ liệu",
        "engineer": "Kỹ sư Chuyên môn",
        "manager": "Quản lý & Lãnh đạo",
    },
    OutputLanguage.EN: {
        "it_professional": "IT Professional",
        "data_analyst": "Data Analyst",
        "engineer": "Engineering Portfolio",
        "manager": "Leadership & Management",
    },
}

_UNICODE_FONT_CANDIDATES = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
)


def _find_unicode_font() -> Path | None:
    for candidate in _UNICODE_FONT_CANDIDATES:
        if candidate.exists():
            return candidate
    return None


def _safe_ascii(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return normalized.encode("ascii", "ignore").decode("ascii")


def generate_qr_code_png(target_url: str) -> bytes:
    """Generate a high-contrast QR code PNG pointing to the public portfolio URL."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(target_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0F172A", back_color="#FFFFFF")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def generate_portfolio_pdf(
    *,
    full_name: str,
    template: str,
    content: PortfolioContentLLMOutput,
    portfolio_url: str,
    experiences: Sequence[LocalizedPortfolioExperience | ExperienceItem] = (),
    educations: Sequence[LocalizedPortfolioEducation | EducationItem] = (),
    certifications: Sequence[LocalizedPortfolioCertification | CertificationItem] = (),
    language: OutputLanguage = OutputLanguage.VI,
    avatar_bytes: bytes | None = None,
    taxonomy_path: str | None = None,
) -> bytes:
    """Render an A4 PDF Portfolio strictly in a single language (VI or EN) with optional avatar."""
    labels = _PDF_LABELS[language]
    template_display = _TEMPLATE_LABELS[language].get(template, template)
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    unicode_font = _find_unicode_font()
    use_unicode = unicode_font is not None
    if unicode_font is not None:
        pdf.add_font("CareerSans", "", str(unicode_font))
        font_family = "CareerSans"
    else:
        font_family = "Helvetica"

    def clean(value: str) -> str:
        return value if use_unicode else _safe_ascii(value)

    header_y = pdf.get_y()
    has_avatar = False
    if avatar_bytes:
        try:
            avatar_size_mm = 22.0
            avatar_x = pdf.l_margin + pdf.epw - avatar_size_mm
            pdf.image(
                io.BytesIO(avatar_bytes),
                x=avatar_x,
                y=header_y,
                w=avatar_size_mm,
                h=avatar_size_mm,
            )
            has_avatar = True
        except Exception:
            has_avatar = False

    header_w = pdf.epw - 26.0 if has_avatar else pdf.epw

    pdf.set_font(font_family, size=20)
    pdf.multi_cell(header_w, 10, clean(full_name), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font_family, size=12)
    pdf.set_text_color(37, 99, 235)
    pdf.multi_cell(header_w, 7, clean(content.hero_title), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font_family, size=9)
    pdf.set_text_color(71, 85, 105)
    meta_parts = [
        f"{labels['portfolio']}: {portfolio_url}",
        f"{labels['template']}: {template_display}",
    ]
    if content.localized_location:
        meta_parts.append(f"{labels['location']}: {content.localized_location}")
    pdf.multi_cell(
        header_w,
        5.5,
        clean(" | ".join(meta_parts)),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    if taxonomy_path:
        pdf.multi_cell(
            header_w,
            5.5,
            clean(f"{labels['industry']}: {taxonomy_path}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )
    if has_avatar and pdf.get_y() < header_y + 24.0:
        pdf.set_y(header_y + 24.0)
    pdf.ln(3)

    pdf.set_text_color(15, 23, 42)
    pdf.set_font(font_family, size=12)
    pdf.cell(pdf.epw, 8, clean(labels["about"]), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font_family, size=10)
    pdf.multi_cell(pdf.epw, 6, clean(content.about), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font(font_family, size=12)
    pdf.cell(pdf.epw, 8, clean(labels["core_skills"]), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font_family, size=10)
    pdf.multi_cell(pdf.epw, 6, clean(", ".join(content.core_skills)), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font(font_family, size=12)
    pdf.cell(pdf.epw, 8, clean(labels["projects"]), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font_family, size=10)
    for proj in content.projects:
        pdf.multi_cell(
            pdf.epw,
            6,
            clean(f"- {proj.name} ({proj.role}): {proj.summary} {labels['impact']}: {proj.impact}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )
    pdf.ln(2)

    effective_experiences = content.experiences if content.experiences else list(experiences)
    if effective_experiences:
        pdf.set_font(font_family, size=12)
        pdf.cell(pdf.epw, 8, clean(labels["experience"]), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_family, size=10)
        for exp in effective_experiences[:6]:
            end_lbl = labels["present"] if exp.is_current else (exp.end_date or "")
            period = f"{exp.start_date} - {end_lbl}" if end_lbl else str(exp.start_date)
            header_line = f"- {exp.position} @ {exp.company} ({period})"
            pdf.multi_cell(pdf.epw, 6, clean(header_line), new_x="LMARGIN", new_y="NEXT")
            if exp.description:
                pdf.set_text_color(71, 85, 105)
                pdf.set_font(font_family, size=9)
                pdf.multi_cell(
                    pdf.epw,
                    5,
                    clean(f"  {exp.description}"),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )
                pdf.set_text_color(15, 23, 42)
                pdf.set_font(font_family, size=10)
        pdf.ln(2)

    effective_educations = content.educations if content.educations else list(educations)
    if effective_educations:
        pdf.set_font(font_family, size=12)
        pdf.cell(pdf.epw, 8, clean(labels["education"]), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_family, size=10)
        for edu in effective_educations[:5]:
            years = ""
            if edu.start_year and edu.end_year:
                years = f" ({edu.start_year} - {edu.end_year})"
            elif edu.end_year:
                years = f" ({edu.end_year})"
            field_part = f" - {edu.field_of_study}" if edu.field_of_study else ""
            pdf.multi_cell(
                pdf.epw,
                6,
                clean(f"- {edu.degree}{field_part} | {edu.institution}{years}"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
        pdf.ln(2)

    effective_certs = content.certifications if content.certifications else list(certifications)
    if effective_certs:
        pdf.set_font(font_family, size=12)
        pdf.cell(pdf.epw, 8, clean(labels["certifications"]), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_family, size=10)
        for cert in effective_certs[:6]:
            pdf.multi_cell(
                pdf.epw,
                6,
                clean(f"- {cert.name} — {cert.issuer}"),
                new_x="LMARGIN",
                new_y="NEXT",
            )

    raw = pdf.output()
    return bytes(raw)
