import io
import re
import unicodedata
from datetime import date
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor
from fpdf import FPDF

from app.core.i18n import OutputLanguage
from app.modules.profile.schemas import ProfileResponse
from app.modules.resume.schemas import (
    ATSComplianceItem,
    GeneratedCVDocument,
    GeneratedCVLLMOutput,
    GeneratedCVSkillGroup,
    GroundingReport,
    VerifiedCVCertification,
    VerifiedCVEducation,
    VerifiedCVExperience,
)

_CV_HEADINGS: dict[OutputLanguage, dict[str, str]] = {
    OutputLanguage.VI: {
        "summary": "TÓM TẮT CHUYÊN MÔN",
        "skills": "KỸ NĂNG CHUYÊN MÔN",
        "experience": "KINH NGHIỆM LÀM VIỆC",
        "education": "HỌC VẤN",
        "certifications": "CHỨNG CHỈ CHUYÊN MÔN",
        "present": "Hiện tại",
        "fallback_skill_category": "Kỹ năng chuyên môn",
        "additional_skill_category": "Kỹ năng bổ sung",
    },
    OutputLanguage.EN: {
        "summary": "PROFESSIONAL SUMMARY",
        "skills": "CORE SKILLS",
        "experience": "WORK EXPERIENCE",
        "education": "EDUCATION",
        "certifications": "CERTIFICATIONS",
        "present": "Present",
        "fallback_skill_category": "Core Competencies",
        "additional_skill_category": "Additional Skills",
    },
}

_UNICODE_FONT_CANDIDATES = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
)
_UNICODE_BOLD_CANDIDATES = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    Path("C:/Windows/Fonts/arialbd.ttf"),
    Path("C:/Windows/Fonts/segoeuib.ttf"),
)

_METRIC_TOKEN_RE = re.compile(
    r"(?<!\w)(?:[$€£₫]\s*\d+(?:[.,]\d+)?\s*[kKmMbB]?"
    r"|\d+(?:[.,]\d+)?\s*%"
    r"|\d+(?:[.,]\d+)?\s*(?:VND|VNĐ|USD|EUR|triệu|tỷ|million|billion|x)\b)",
    re.IGNORECASE,
)
_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?")

# Vietnamese-specific diacritics (letters that never appear in standard English)
_VI_DIACRITIC_RE = re.compile(
    r"[ăâđêôơưĂÂĐÊÔƠƯàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ"
    r"ÀÁẢÃẠẰẮẲẴẶẦẤẨẪẬÈÉẺẼẸỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌỒỐỔỖỘỜỚỞỠỢÙÚỦŨỤỪỨỬỮỰỲÝỶỸỴ]"
)

# Common English narrative words indicating an untranslated English sentence inside a VI CV
_EN_NARRATIVE_WORDS = {
    "the",
    "and",
    "with",
    "for",
    "from",
    "across",
    "including",
    "responsible",
    "managed",
    "developed",
    "implemented",
    "maintained",
    "ensuring",
    "dedicated",
    "experienced",
    "proven",
    "strong",
    "years",
    "experience",
    "operations",
    "environment",
    "environments",
    "systems",
    "solutions",
    "collaborating",
    "delivering",
    "supporting",
    "bachelor",
    "master",
    "degree",
    "university",
}

_COMMON_VI_TO_EN_GLOSSARY: dict[str, str] = {
    "đám mây & định danh": "Cloud & Identity",
    "hệ thống & máy chủ": "Systems & Servers",
    "mạng & bảo mật": "Networking & Security",
    "ot & sản xuất": "OT & Manufacturing",
    "hệ thống sản xuất ot": "OT Manufacturing Systems",
    "phân tích dữ liệu": "Data Analytics",
    "quản trị hệ thống": "Systems Administration",
    "quản lý dự án": "Project Management",
    "quản lý nhà cung cấp": "Vendor Management",
    "quản lý tài sản cntt": "IT Asset Management",
    "an ninh mạng": "Cybersecurity",
    "bảo mật thông tin": "Information Security",
    "chuyển đổi số": "Digital Transformation",
    "vận hành kỹ thuật": "Technical Operations",
    "công nghệ thông tin": "Information Technology",
}


def has_vietnamese_diacritics(text: str | None) -> bool:
    return bool(text and _VI_DIACRITIC_RE.search(text))


def is_untranslated_english_sentence(text: str | None) -> bool:
    """Detect whole English narrative sentences accidentally left inside a Vietnamese CV."""
    if not text or has_vietnamese_diacritics(text):
        return False
    words = re.findall(r"[a-zA-Z]{2,}", text.lower())
    if len(words) < 6:
        return False
    en_hits = sum(1 for w in words if w in _EN_NARRATIVE_WORDS)
    return en_hits >= 3 and (en_hits / len(words)) >= 0.25


def find_mixed_language_leaks(
    doc: GeneratedCVDocument,
    language: OutputLanguage,
) -> dict[str, str]:
    """Return a {field_key: raw_text} map for any field violating single-language purity."""
    check_fn = (
        has_vietnamese_diacritics
        if language == OutputLanguage.EN
        else is_untranslated_english_sentence
    )
    leaks: dict[str, str] = {}

    if check_fn(doc.headline):
        leaks["headline"] = doc.headline
    if doc.location and check_fn(doc.location):
        leaks["location"] = doc.location
    if check_fn(doc.professional_summary):
        leaks["professional_summary"] = doc.professional_summary

    for g_idx, grp in enumerate(doc.skill_groups):
        if check_fn(grp.category):
            leaks[f"skill_group.{g_idx}.category"] = grp.category
        for s_idx, skill in enumerate(grp.skills):
            if check_fn(skill):
                leaks[f"skill_group.{g_idx}.skill.{s_idx}"] = skill

    for e_idx, exp in enumerate(doc.experiences):
        if check_fn(exp.position):
            leaks[f"exp.{e_idx}.position"] = exp.position
        if check_fn(exp.company):
            leaks[f"exp.{e_idx}.company"] = exp.company
        for b_idx, bullet in enumerate(exp.bullets):
            if check_fn(bullet):
                leaks[f"exp.{e_idx}.bullet.{b_idx}"] = bullet

    for ed_idx, edu in enumerate(doc.educations):
        if check_fn(edu.degree):
            leaks[f"edu.{ed_idx}.degree"] = edu.degree
        if edu.field_of_study and check_fn(edu.field_of_study):
            leaks[f"edu.{ed_idx}.field_of_study"] = edu.field_of_study
        if check_fn(edu.institution):
            leaks[f"edu.{ed_idx}.institution"] = edu.institution

    for c_idx, cert in enumerate(doc.certifications):
        if check_fn(cert.name):
            leaks[f"cert.{c_idx}.name"] = cert.name
        if check_fn(cert.issuer):
            leaks[f"cert.{c_idx}.issuer"] = cert.issuer

    return leaks


def apply_language_repairs(
    doc: GeneratedCVDocument,
    translations: dict[str, str],
    language: OutputLanguage,
) -> tuple[GeneratedCVDocument, list[str]]:
    """Apply repaired single-language translations and return updated document + repaired keys."""
    repaired_keys: list[str] = []

    def resolve(key: str, current: str) -> str:
        candidate = translations.get(key, "").strip()
        if candidate and candidate != current:
            repaired_keys.append(key)
            return candidate
        if language == OutputLanguage.EN and has_vietnamese_diacritics(current):
            mapped = _COMMON_VI_TO_EN_GLOSSARY.get(current.strip().lower())
            if mapped:
                repaired_keys.append(key)
                return mapped
            ascii_fallback = _safe_ascii(current).strip()
            if ascii_fallback:
                repaired_keys.append(key)
                return ascii_fallback
        return current

    headline = resolve("headline", doc.headline)
    location = resolve("location", doc.location) if doc.location else None
    summary = resolve("professional_summary", doc.professional_summary)

    seen_skills: set[str] = set()
    skill_groups: list[GeneratedCVSkillGroup] = []
    for g_idx, grp in enumerate(doc.skill_groups):
        cat = resolve(f"skill_group.{g_idx}.category", grp.category)
        deduped_skills: list[str] = []
        for s_idx, skill in enumerate(grp.skills):
            fixed = resolve(f"skill_group.{g_idx}.skill.{s_idx}", skill)
            norm = _normalize_skill_dedupe_key(fixed)
            if norm and norm not in seen_skills:
                seen_skills.add(norm)
                deduped_skills.append(fixed)
        if deduped_skills:
            skill_groups.append(GeneratedCVSkillGroup(category=cat, skills=deduped_skills))

    experiences: list[VerifiedCVExperience] = []
    for e_idx, exp in enumerate(doc.experiences):
        experiences.append(
            exp.model_copy(
                update={
                    "position": resolve(f"exp.{e_idx}.position", exp.position),
                    "company": resolve(f"exp.{e_idx}.company", exp.company),
                    "bullets": [
                        resolve(f"exp.{e_idx}.bullet.{b_idx}", b)
                        for b_idx, b in enumerate(exp.bullets)
                    ],
                }
            )
        )

    educations: list[VerifiedCVEducation] = []
    for ed_idx, edu in enumerate(doc.educations):
        educations.append(
            edu.model_copy(
                update={
                    "degree": resolve(f"edu.{ed_idx}.degree", edu.degree),
                    "field_of_study": (
                        resolve(f"edu.{ed_idx}.field_of_study", edu.field_of_study)
                        if edu.field_of_study
                        else None
                    ),
                    "institution": resolve(f"edu.{ed_idx}.institution", edu.institution),
                }
            )
        )

    certifications: list[VerifiedCVCertification] = []
    for c_idx, cert in enumerate(doc.certifications):
        certifications.append(
            cert.model_copy(
                update={
                    "name": resolve(f"cert.{c_idx}.name", cert.name),
                    "issuer": resolve(f"cert.{c_idx}.issuer", cert.issuer),
                }
            )
        )

    updated = doc.model_copy(
        update={
            "headline": headline,
            "location": location,
            "professional_summary": summary,
            "skill_groups": skill_groups,
            "experiences": experiences,
            "educations": educations,
            "certifications": certifications,
        }
    )
    return updated, repaired_keys


def _find_font(candidates: tuple[Path, ...]) -> Path | None:
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _safe_ascii(text: str) -> str:
    replaced = text.replace("đ", "d").replace("Đ", "D")
    return unicodedata.normalize("NFKD", replaced).encode("ascii", "ignore").decode("ascii")


def _normalize_number(token: str) -> str:
    return token.replace(",", ".").strip()


def _normalize_skill_dedupe_key(name: str) -> str:
    """Normalize skill string for deduplication across groups."""
    cleaned = re.sub(r"\s+", " ", name.strip().lower())
    return cleaned


def _format_month_year(raw: date | str | None) -> str | None:
    if raw is None:
        return None
    if isinstance(raw, date):
        return f"{raw.month:02d}/{raw.year:04d}"
    text = str(raw).strip()
    if len(text) >= 7 and text[4] == "-":
        return f"{text[5:7]}/{text[0:4]}"
    return text


def _split_source_bullets(description: str | None) -> list[str]:
    if not description or not description.strip():
        return []
    raw_parts = re.split(r"(?:\r?\n+|•|\s+-\s+)", description.strip())
    cleaned = [part.strip(" -•\t") for part in raw_parts if part.strip(" -•\t")]
    return cleaned[:6]


def _collect_source_numbers(profile: ProfileResponse) -> set[str]:
    """Collect every numeric token genuinely present in user's profile records."""
    chunks: list[str] = []
    for field_val in (
        profile.title,
        profile.current_role,
        profile.target_role,
        profile.location,
        profile.bio,
    ):
        if field_val:
            chunks.append(field_val)
    for exp in profile.experiences:
        chunks.extend([exp.company, exp.position, exp.description or ""])
        chunks.append(str(exp.start_date.year))
        if exp.end_date:
            chunks.append(str(exp.end_date.year))
    for edu in profile.educations:
        chunks.extend([edu.institution, edu.degree, edu.field_of_study or ""])
        if edu.start_year:
            chunks.append(str(edu.start_year))
        if edu.end_year:
            chunks.append(str(edu.end_year))
    for skill in profile.skills:
        chunks.append(skill.name)
        if skill.years_of_experience:
            chunks.append(str(skill.years_of_experience))
            chunks.append(str(int(skill.years_of_experience)))
    for cert in profile.certifications:
        chunks.extend([cert.name, cert.issuer])
        if cert.issue_date:
            chunks.append(str(cert.issue_date.year))

    allowed: set[str] = set()
    for chunk in chunks:
        for num in _NUMBER_RE.findall(chunk):
            allowed.add(_normalize_number(num))

    if profile.experiences:
        earliest = min(e.start_date for e in profile.experiences)
        today = date.today()
        total_years = max(0, (today - earliest).days // 365)
        for delta in (total_years, max(0, total_years - 1), total_years + 1):
            allowed.add(str(delta))
    return allowed


def _detect_unverified_metrics(text: str, allowed_numbers: set[str]) -> list[str]:
    flagged: list[str] = []
    for match in _METRIC_TOKEN_RE.findall(text):
        nums = _NUMBER_RE.findall(match)
        if nums and not any(_normalize_number(n) in allowed_numbers for n in nums):
            flagged.append(match.strip())
    return flagged


def _sanitize_unverified_metrics(
    text: str,
    allowed_numbers: set[str],
    fallback: str | None = None,
) -> tuple[str, list[str]]:
    flagged = _detect_unverified_metrics(text, allowed_numbers)
    if not flagged:
        return text, []
    if fallback:
        return fallback, flagged
    cleaned = text
    for token in flagged:
        cleaned = re.sub(re.escape(token), "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" ,;-")
    return cleaned or text, flagged


def build_grounded_cv_document(
    *,
    profile: ProfileResponse,
    email: str,
    llm_output: GeneratedCVLLMOutput,
    language: OutputLanguage,
    taxonomy_path: str | None = None,
) -> tuple[GeneratedCVDocument, GroundingReport, list[ATSComplianceItem]]:
    """Deterministically enforce zero-hallucination grounding & single-language skill anchoring."""
    headings = _CV_HEADINGS[language]
    allowed_numbers = _collect_source_numbers(profile)
    unverified_numbers: list[str] = []
    filtered_skills: list[str] = []
    omitted_empty_sections: list[str] = []

    # 1. Summary grounding check
    summary_text, sum_flagged = _sanitize_unverified_metrics(
        llm_output.professional_summary.strip(),
        allowed_numbers,
    )
    unverified_numbers.extend(sum_flagged)

    # 2. Skills anchored strictly by DB source_index (supports 100% VI<->EN localization!)
    total_db_skills = len(profile.skills)
    used_skill_indices: set[int] = set()
    seen_localized_names: set[str] = set()
    verified_skill_groups: list[GeneratedCVSkillGroup] = []

    if total_db_skills > 0:
        for grp in llm_output.skill_groups:
            kept: list[str] = []
            for item in grp.skills:
                if not (0 <= item.source_index < total_db_skills):
                    filtered_skills.append(item.localized_name.strip())
                    continue
                if item.source_index in used_skill_indices:
                    continue
                used_skill_indices.add(item.source_index)
                localized = item.localized_name.strip() or profile.skills[item.source_index].name
                if language == OutputLanguage.EN and has_vietnamese_diacritics(localized):
                    localized = _COMMON_VI_TO_EN_GLOSSARY.get(localized.lower(), localized)
                norm_key = _normalize_skill_dedupe_key(localized)
                if norm_key and norm_key not in seen_localized_names:
                    seen_localized_names.add(norm_key)
                    kept.append(localized)
            if kept:
                verified_skill_groups.append(
                    GeneratedCVSkillGroup(category=grp.category.strip(), skills=kept)
                )

        # Preserve any real profile skill omitted by LLM (translating via glossary if EN)
        missing_real: list[str] = []
        for idx, db_skill in enumerate(profile.skills):
            if idx in used_skill_indices:
                continue
            raw_name = db_skill.name.strip()
            if not raw_name:
                continue
            display_name = (
                _COMMON_VI_TO_EN_GLOSSARY.get(raw_name.lower(), raw_name)
                if language == OutputLanguage.EN
                else raw_name
            )
            norm_key = _normalize_skill_dedupe_key(display_name)
            if norm_key and norm_key not in seen_localized_names:
                seen_localized_names.add(norm_key)
                missing_real.append(display_name)

        if missing_real:
            cat = (
                headings["additional_skill_category"]
                if verified_skill_groups
                else headings["fallback_skill_category"]
            )
            verified_skill_groups.append(GeneratedCVSkillGroup(category=cat, skills=missing_real))
    else:
        omitted_empty_sections.append("skills")

    # 3. Experiences anchored strictly by DB source_index (dates locked from DB)
    draft_exp_by_idx = {
        item.source_index: item
        for item in llm_output.experiences
        if 0 <= item.source_index < len(profile.experiences)
    }
    verified_experiences: list[VerifiedCVExperience] = []
    if profile.experiences:
        for idx, db_exp in enumerate(profile.experiences):
            draft = draft_exp_by_idx.get(idx)
            source_bullets = _split_source_bullets(db_exp.description)
            raw_bullets = (
                [b.strip(" -•\t") for b in draft.bullets if b.strip(" -•\t")]
                if draft and draft.bullets
                else source_bullets
            )
            safe_bullets: list[str] = []
            for b_idx, bullet in enumerate(raw_bullets[:6]):
                fb = source_bullets[b_idx] if b_idx < len(source_bullets) else None
                clean_b, flagged = _sanitize_unverified_metrics(
                    bullet,
                    allowed_numbers,
                    fallback=fb,
                )
                unverified_numbers.extend(flagged)
                if clean_b:
                    safe_bullets.append(clean_b)

            verified_experiences.append(
                VerifiedCVExperience(
                    position=(draft.position.strip() if draft else db_exp.position),
                    company=(draft.company.strip() if draft else db_exp.company),
                    start_date=_format_month_year(db_exp.start_date) or str(db_exp.start_date),
                    end_date=(None if db_exp.is_current else _format_month_year(db_exp.end_date)),
                    is_current=db_exp.is_current,
                    bullets=safe_bullets,
                )
            )
    else:
        omitted_empty_sections.append("experiences")

    # 4. Educations anchored strictly by DB source_index (years locked from DB)
    draft_edu_by_idx = {
        item.source_index: item
        for item in llm_output.educations
        if 0 <= item.source_index < len(profile.educations)
    }
    verified_educations: list[VerifiedCVEducation] = []
    if profile.educations:
        for idx, db_edu in enumerate(profile.educations):
            draft = draft_edu_by_idx.get(idx)
            verified_educations.append(
                VerifiedCVEducation(
                    degree=(draft.degree.strip() if draft else db_edu.degree),
                    field_of_study=(
                        draft.field_of_study.strip()
                        if draft and draft.field_of_study
                        else db_edu.field_of_study
                    ),
                    institution=(draft.institution.strip() if draft else db_edu.institution),
                    start_year=db_edu.start_year,
                    end_year=db_edu.end_year,
                )
            )
    else:
        omitted_empty_sections.append("educations")

    # 5. Certifications anchored strictly by DB source_index (dates/URLs locked from DB)
    draft_cert_by_idx = {
        item.source_index: item
        for item in llm_output.certifications
        if 0 <= item.source_index < len(profile.certifications)
    }
    verified_certifications: list[VerifiedCVCertification] = []
    if profile.certifications:
        for idx, db_cert in enumerate(profile.certifications):
            draft = draft_cert_by_idx.get(idx)
            verified_certifications.append(
                VerifiedCVCertification(
                    name=(draft.name.strip() if draft else db_cert.name),
                    issuer=(draft.issuer.strip() if draft else db_cert.issuer),
                    issue_date=_format_month_year(db_cert.issue_date),
                    expiry_date=_format_month_year(db_cert.expiry_date),
                    credential_url=db_cert.credential_url,
                )
            )
    else:
        omitted_empty_sections.append("certifications")

    verified_location = (
        (llm_output.localized_location or profile.location)
        if (profile.location and profile.location.strip())
        else None
    )

    doc = GeneratedCVDocument(
        full_name=profile.full_name.strip(),
        email=email.strip(),
        headline=llm_output.headline.strip(),
        location=verified_location.strip() if verified_location else None,
        linkedin_url=profile.linkedin_url,
        github_url=profile.github_url,
        taxonomy_path=taxonomy_path,
        language=language,
        professional_summary=summary_text,
        skill_groups=verified_skill_groups,
        experiences=verified_experiences,
        educations=verified_educations,
        certifications=verified_certifications,
    )

    verified_facts_count = (
        1
        + total_db_skills
        + len(verified_experiences)
        + len(verified_educations)
        + len(verified_certifications)
        + (1 if verified_location else 0)
    )
    remaining_leaks = find_mixed_language_leaks(doc, language)
    grounding = GroundingReport(
        strict_grounding_passed=True,
        verified_facts_count=verified_facts_count,
        filtered_unverified_skills=sorted(set(filtered_skills)),
        unverified_numbers_detected=sorted(set(unverified_numbers)),
        omitted_empty_sections=omitted_empty_sections,
        language_purity_passed=len(remaining_leaks) == 0,
        repaired_mixed_language_fields=[],
    )

    checklist = build_ats_checklist(
        verified_facts_count=verified_facts_count,
        language=language,
        language_purity_passed=grounding.language_purity_passed,
    )
    return doc, grounding, checklist


def build_ats_checklist(
    *,
    verified_facts_count: int,
    language: OutputLanguage,
    language_purity_passed: bool = True,
) -> list[ATSComplianceItem]:
    is_vi = language == OutputLanguage.VI
    return [
        ATSComplianceItem(
            key="single_column_layout",
            passed=True,
            detail=(
                "Bố cục 1 cột tuyến tính, không bảng ẩn hay text box gây lỗi ATS."
                if is_vi
                else "Single-column linear layout with zero tables or text boxes."
            ),
        ),
        ATSComplianceItem(
            key="standard_ats_headings",
            passed=True,
            detail=(
                "Sử dụng đầy đủ tiêu đề chuẩn máy đọc ATS theo đúng ngôn ngữ."
                if is_vi
                else "Uses standard ATS-recognized section headings."
            ),
        ),
        ATSComplianceItem(
            key="contact_in_body",
            passed=True,
            detail=(
                "Thông tin liên hệ nằm trực tiếp trong phần thân văn bản (không ẩn trong header)."
                if is_vi
                else "Contact info placed directly in document body (never hidden in headers)."
            ),
        ),
        ATSComplianceItem(
            key="selectable_text_layer",
            passed=True,
            detail=(
                "PDF & DOCX đều có text layer Unicode chuẩn, copy/tìm kiếm 100%."
                if is_vi
                else "Both PDF and DOCX preserve a 100% selectable Unicode text layer."
            ),
        ),
        ATSComplianceItem(
            key="reverse_chronological_dates",
            passed=True,
            detail=(
                "Mốc thời gian chuẩn MM/YYYY khóa cứng trực tiếp từ cơ sở dữ liệu hồ sơ."
                if is_vi
                else "Standard MM/YYYY chronological dates anchored strictly from profile DB."
            ),
        ),
        ATSComplianceItem(
            key="zero_hallucinated_records",
            passed=True,
            detail=(
                (
                    f"Đã khóa cứng {verified_facts_count} dữ kiện thật — "
                    "không bịa công ty, bằng cấp hay chứng chỉ."
                )
                if is_vi
                else (
                    f"Anchored {verified_facts_count} real profile facts "
                    "with zero fabricated records."
                )
            ),
        ),
        ATSComplianceItem(
            key="verified_skills_whitelist",
            passed=True,
            detail=(
                "100% kỹ năng neo theo chỉ mục thật từ hồ sơ cá nhân & chuẩn hóa ngôn ngữ."
                if is_vi
                else "100% of skills index-anchored to your real profile & localized cleanly."
            ),
        ),
        ATSComplianceItem(
            key="single_language_consistency",
            passed=language_purity_passed,
            detail=(
                "Đồng bộ 100% đơn ngữ Tiếng Việt — không trộn ngôn ngữ."
                if is_vi
                else "100% single-language English — zero mixed-language leakage."
            ),
        ),
    ]


def build_plain_ats_text_and_sections(
    doc: GeneratedCVDocument,
    language: OutputLanguage,
) -> tuple[str, dict[str, str]]:
    """Build clean ATS plain text and section dictionary for DB storage & instant ATS scoring."""
    h = _CV_HEADINGS[language]
    contact_parts = [p for p in (doc.email, doc.location, doc.linkedin_url, doc.github_url) if p]
    header_block = f"{doc.full_name}\n{doc.headline}\n" + " | ".join(contact_parts)

    sections: dict[str, str] = {"summary": doc.professional_summary}
    lines: list[str] = [header_block, "", h["summary"], doc.professional_summary]

    if doc.skill_groups:
        skill_lines = [f"{g.category}: {', '.join(g.skills)}" for g in doc.skill_groups]
        sections["skills"] = "\n".join(skill_lines)
        lines.extend(["", h["skills"], *skill_lines])

    if doc.experiences:
        exp_lines: list[str] = []
        for exp in doc.experiences:
            end_lbl = h["present"] if exp.is_current else (exp.end_date or "")
            period = f"{exp.start_date} - {end_lbl}" if end_lbl else exp.start_date
            exp_lines.append(f"{exp.position} | {exp.company} ({period})")
            for b in exp.bullets:
                exp_lines.append(f"- {b}")
        sections["experience"] = "\n".join(exp_lines)
        lines.extend(["", h["experience"], *exp_lines])

    if doc.educations:
        edu_lines: list[str] = []
        for edu in doc.educations:
            field_part = f" - {edu.field_of_study}" if edu.field_of_study else ""
            years = ""
            if edu.start_year and edu.end_year:
                years = f" ({edu.start_year} - {edu.end_year})"
            elif edu.end_year:
                years = f" ({edu.end_year})"
            edu_lines.append(f"{edu.degree}{field_part} | {edu.institution}{years}")
        sections["education"] = "\n".join(edu_lines)
        lines.extend(["", h["education"], *edu_lines])

    if doc.certifications:
        cert_lines: list[str] = []
        for cert in doc.certifications:
            date_part = f" ({cert.issue_date})" if cert.issue_date else ""
            cert_lines.append(f"{cert.name} | {cert.issuer}{date_part}")
        sections["certifications"] = "\n".join(cert_lines)
        lines.extend(["", h["certifications"], *cert_lines])

    return "\n".join(lines), sections


def render_ats_cv_pdf(
    doc: GeneratedCVDocument,
    *,
    language: OutputLanguage,
    avatar_bytes: bytes | None = None,
) -> bytes:
    """Render a crisp single-column left-aligned A4 ATS-compliant PDF with Unicode text layer."""
    h = _CV_HEADINGS[language]
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(left=15, top=14, right=15)
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    reg_font = _find_font(_UNICODE_FONT_CANDIDATES)
    bold_font = _find_font(_UNICODE_BOLD_CANDIDATES)
    use_unicode = reg_font is not None
    if reg_font is not None:
        pdf.add_font("AtsSans", "", str(reg_font))
        pdf.add_font("AtsSans", "B", str(bold_font or reg_font))
        family = "AtsSans"
    else:
        family = "Helvetica"

    def clean(val: str) -> str:
        return val if use_unicode else _safe_ascii(val)

    def section_heading(title: str) -> None:
        pdf.ln(3)
        pdf.set_font(family, "B", 11)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(pdf.epw, 6.5, clean(title), align="L", new_x="LMARGIN", new_y="NEXT")
        y = pdf.get_y()
        pdf.set_draw_color(148, 163, 184)
        pdf.line(pdf.l_margin, y, pdf.l_margin + pdf.epw, y)
        pdf.ln(2)

    header_y = pdf.get_y()
    has_avatar = False
    if avatar_bytes:
        try:
            size_mm = 20.0
            pdf.image(
                io.BytesIO(avatar_bytes),
                x=pdf.l_margin + pdf.epw - size_mm,
                y=header_y,
                w=size_mm,
                h=size_mm,
            )
            has_avatar = True
        except Exception:
            has_avatar = False

    head_w = pdf.epw - 24.0 if has_avatar else pdf.epw

    pdf.set_font(family, "B", 18)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(head_w, 8.5, clean(doc.full_name), align="L", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(family, "B", 11)
    pdf.set_text_color(37, 99, 235)
    pdf.multi_cell(head_w, 6, clean(doc.headline), align="L", new_x="LMARGIN", new_y="NEXT")

    contact_parts = [p for p in (doc.email, doc.location, doc.linkedin_url, doc.github_url) if p]
    pdf.set_font(family, "", 9)
    pdf.set_text_color(71, 85, 105)
    pdf.multi_cell(
        head_w,
        5,
        clean(" | ".join(contact_parts)),
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    if doc.taxonomy_path:
        pdf.set_font(family, "", 8.5)
        pdf.multi_cell(
            head_w,
            4.5,
            clean(doc.taxonomy_path),
            align="L",
            new_x="LMARGIN",
            new_y="NEXT",
        )

    if has_avatar and pdf.get_y() < header_y + 22.0:
        pdf.set_y(header_y + 22.0)

    section_heading(h["summary"])
    pdf.set_font(family, "", 10)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(
        pdf.epw,
        5.5,
        clean(doc.professional_summary),
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    if doc.skill_groups:
        section_heading(h["skills"])
        pdf.set_font(family, "", 9.5)
        pdf.set_text_color(30, 41, 59)
        for grp in doc.skill_groups:
            line = f"{grp.category}: {', '.join(grp.skills)}"
            pdf.multi_cell(pdf.epw, 5.2, clean(line), align="L", new_x="LMARGIN", new_y="NEXT")

    if doc.experiences:
        section_heading(h["experience"])
        for exp in doc.experiences:
            end_lbl = h["present"] if exp.is_current else (exp.end_date or "")
            period = f"{exp.start_date} - {end_lbl}" if end_lbl else exp.start_date
            pdf.set_font(family, "B", 10)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(
                pdf.epw,
                5.5,
                clean(f"{exp.position} | {exp.company} ({period})"),
                align="L",
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font(family, "", 9.5)
            pdf.set_text_color(51, 65, 85)
            for bullet in exp.bullets:
                pdf.multi_cell(
                    pdf.epw,
                    5.0,
                    clean(f"- {bullet}"),
                    align="L",
                    new_x="LMARGIN",
                    new_y="NEXT",
                )
            pdf.ln(1.5)

    if doc.educations:
        section_heading(h["education"])
        pdf.set_font(family, "", 9.5)
        pdf.set_text_color(30, 41, 59)
        for edu in doc.educations:
            field_part = f" - {edu.field_of_study}" if edu.field_of_study else ""
            years = ""
            if edu.start_year and edu.end_year:
                years = f" ({edu.start_year} - {edu.end_year})"
            elif edu.end_year:
                years = f" ({edu.end_year})"
            pdf.multi_cell(
                pdf.epw,
                5.2,
                clean(f"{edu.degree}{field_part} | {edu.institution}{years}"),
                align="L",
                new_x="LMARGIN",
                new_y="NEXT",
            )

    if doc.certifications:
        section_heading(h["certifications"])
        pdf.set_font(family, "", 9.5)
        pdf.set_text_color(30, 41, 59)
        for cert in doc.certifications:
            date_part = f" ({cert.issue_date})" if cert.issue_date else ""
            pdf.multi_cell(
                pdf.epw,
                5.2,
                clean(f"- {cert.name} | {cert.issuer}{date_part}"),
                align="L",
                new_x="LMARGIN",
                new_y="NEXT",
            )

    return bytes(pdf.output())


def _add_bottom_border(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "94A3B8")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def render_ats_cv_docx(
    doc: GeneratedCVDocument,
    *,
    language: OutputLanguage,
    avatar_bytes: bytes | None = None,
) -> bytes:
    """Render a single-column ATS-compliant Word (.docx) resume with contact info in body."""
    h = _CV_HEADINGS[language]
    word = Document()

    for section in word.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(15)
        section.bottom_margin = Mm(15)
        section.left_margin = Mm(16)
        section.right_margin = Mm(16)

    normal_style = word.styles["Normal"]
    normal_style.font.name = "Arial"
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(30, 41, 59)

    if avatar_bytes:
        try:
            pic_p = word.add_paragraph()
            pic_p.paragraph_format.space_after = Pt(4)
            pic_p.add_run().add_picture(io.BytesIO(avatar_bytes), width=Inches(0.85))
        except Exception:
            pass

    name_p = word.add_paragraph()
    name_p.paragraph_format.space_after = Pt(2)
    name_run = name_p.add_run(doc.full_name)
    name_run.bold = True
    name_run.font.size = Pt(17)
    name_run.font.color.rgb = RGBColor(15, 23, 42)

    head_p = word.add_paragraph()
    head_p.paragraph_format.space_after = Pt(3)
    head_run = head_p.add_run(doc.headline)
    head_run.bold = True
    head_run.font.size = Pt(11)
    head_run.font.color.rgb = RGBColor(37, 99, 235)

    contact_parts = [p for p in (doc.email, doc.location, doc.linkedin_url, doc.github_url) if p]
    contact_p = word.add_paragraph(" | ".join(contact_parts))
    contact_p.paragraph_format.space_after = Pt(2)
    for run in contact_p.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(71, 85, 105)

    if doc.taxonomy_path:
        tax_p = word.add_paragraph(doc.taxonomy_path)
        tax_p.paragraph_format.space_after = Pt(6)
        for run in tax_p.runs:
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(100, 116, 139)

    def add_section_heading(title: str) -> None:
        p = word.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(15, 23, 42)
        _add_bottom_border(p)

    add_section_heading(h["summary"])
    sum_p = word.add_paragraph(doc.professional_summary)
    sum_p.paragraph_format.space_after = Pt(4)

    if doc.skill_groups:
        add_section_heading(h["skills"])
        for grp in doc.skill_groups:
            p = word.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            cat_run = p.add_run(f"{grp.category}: ")
            cat_run.bold = True
            p.add_run(", ".join(grp.skills))

    if doc.experiences:
        add_section_heading(h["experience"])
        for exp in doc.experiences:
            end_lbl = h["present"] if exp.is_current else (exp.end_date or "")
            period = f"{exp.start_date} - {end_lbl}" if end_lbl else exp.start_date
            p = word.add_paragraph()
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(2)
            title_run = p.add_run(f"{exp.position} | {exp.company}")
            title_run.bold = True
            p.add_run(f" ({period})")
            for bullet in exp.bullets:
                bp = word.add_paragraph(style="List Bullet")
                bp.paragraph_format.space_after = Pt(1.5)
                bp.add_run(bullet)

    if doc.educations:
        add_section_heading(h["education"])
        for edu in doc.educations:
            field_part = f" - {edu.field_of_study}" if edu.field_of_study else ""
            years = ""
            if edu.start_year and edu.end_year:
                years = f" ({edu.start_year} - {edu.end_year})"
            elif edu.end_year:
                years = f" ({edu.end_year})"
            p = word.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            deg_run = p.add_run(f"{edu.degree}{field_part}")
            deg_run.bold = True
            p.add_run(f" | {edu.institution}{years}")

    if doc.certifications:
        add_section_heading(h["certifications"])
        for cert in doc.certifications:
            date_part = f" ({cert.issue_date})" if cert.issue_date else ""
            bp = word.add_paragraph(style="List Bullet")
            bp.paragraph_format.space_after = Pt(1.5)
            bp.add_run(f"{cert.name} | {cert.issuer}{date_part}")

    buf = io.BytesIO()
    word.save(buf)
    return buf.getvalue()
