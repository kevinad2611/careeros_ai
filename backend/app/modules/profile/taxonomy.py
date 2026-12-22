from pydantic import BaseModel

from app.core.i18n import OutputLanguage


class TaxonomySpecialization(BaseModel):
    code: str
    name_vi: str
    name_en: str


class TaxonomySector(BaseModel):
    code: str
    name_vi: str
    name_en: str
    specializations: list[TaxonomySpecialization]


class TaxonomyGroup(BaseModel):
    code: str
    name_vi: str
    name_en: str
    sectors: list[TaxonomySector]


CAREER_TAXONOMY_TREE: tuple[TaxonomyGroup, ...] = (
    TaxonomyGroup(
        code="tech-data",
        name_vi="Công nghệ & Dữ liệu",
        name_en="Technology & Data",
        sectors=[
            TaxonomySector(
                code="it-software",
                name_vi="Công nghệ thông tin (IT) & Phần mềm",
                name_en="Information Technology (IT) & Software",
                specializations=[
                    TaxonomySpecialization(
                        code="software-development",
                        name_vi="Phát triển phần mềm",
                        name_en="Software Development",
                    ),
                    TaxonomySpecialization(
                        code="systems-administration",
                        name_vi="Quản trị hệ thống",
                        name_en="Systems Administration",
                    ),
                    TaxonomySpecialization(
                        code="network-infrastructure",
                        name_vi="Hạ tầng mạng",
                        name_en="Network Infrastructure",
                    ),
                    TaxonomySpecialization(
                        code="technical-operations",
                        name_vi="Vận hành kỹ thuật",
                        name_en="Technical Operations",
                    ),
                ],
            ),
            TaxonomySector(
                code="ai-data-science",
                name_vi="Trí tuệ nhân tạo (AI) & Khoa học dữ liệu",
                name_en="Artificial Intelligence (AI) & Data Science",
                specializations=[
                    TaxonomySpecialization(
                        code="ai-model-engineering",
                        name_vi="Xây dựng mô hình AI",
                        name_en="AI Model Engineering",
                    ),
                    TaxonomySpecialization(
                        code="big-data-analytics",
                        name_vi="Phân tích dữ liệu lớn (Data Analytics)",
                        name_en="Big Data Analytics",
                    ),
                    TaxonomySpecialization(
                        code="process-automation",
                        name_vi="Tự động hóa quy trình",
                        name_en="Process Automation",
                    ),
                ],
            ),
            TaxonomySector(
                code="cybersecurity-fintech",
                name_vi="An ninh mạng & Công nghệ tài chính (Fintech)",
                name_en="Cybersecurity & Financial Technology (Fintech)",
                specializations=[
                    TaxonomySpecialization(
                        code="information-security",
                        name_vi="Bảo mật thông tin",
                        name_en="Information Security",
                    ),
                    TaxonomySpecialization(
                        code="digital-payments",
                        name_vi="Thanh toán số",
                        name_en="Digital Payments",
                    ),
                    TaxonomySpecialization(
                        code="digital-banking",
                        name_vi="Ngân hàng số",
                        name_en="Digital Banking",
                    ),
                ],
            ),
        ],
    ),
    TaxonomyGroup(
        code="business-marketing-supply-chain",
        name_vi="Kinh doanh, Marketing & Chuỗi cung ứng",
        name_en="Business, Marketing & Supply Chain",
        sectors=[
            TaxonomySector(
                code="sales-ecommerce",
                name_vi="Kinh doanh, Bán hàng & Thương mại điện tử",
                name_en="Sales, Business & E-commerce",
                specializations=[
                    TaxonomySpecialization(
                        code="sales-consulting",
                        name_vi="Tư vấn bán hàng",
                        name_en="Sales Consulting",
                    ),
                    TaxonomySpecialization(
                        code="business-development",
                        name_vi="Phát triển thị trường",
                        name_en="Business Development",
                    ),
                    TaxonomySpecialization(
                        code="affiliate-marketing",
                        name_vi="Affiliate Marketing",
                        name_en="Affiliate Marketing",
                    ),
                    TaxonomySpecialization(
                        code="omnichannel-sales",
                        name_vi="Bán hàng đa kênh",
                        name_en="Omnichannel Sales",
                    ),
                ],
            ),
            TaxonomySector(
                code="marketing-digital-media",
                name_vi="Marketing & Truyền thông số",
                name_en="Marketing & Digital Media",
                specializations=[
                    TaxonomySpecialization(
                        code="digital-marketing",
                        name_vi="Digital Marketing",
                        name_en="Digital Marketing",
                    ),
                    TaxonomySpecialization(
                        code="seo",
                        name_vi="SEO",
                        name_en="Search Engine Optimization (SEO)",
                    ),
                    TaxonomySpecialization(
                        code="content-creation",
                        name_vi="Sáng tạo nội dung",
                        name_en="Content Creation",
                    ),
                    TaxonomySpecialization(
                        code="advertising",
                        name_vi="Quảng cáo",
                        name_en="Advertising",
                    ),
                    TaxonomySpecialization(
                        code="public-relations",
                        name_vi="PR",
                        name_en="Public Relations (PR)",
                    ),
                    TaxonomySpecialization(
                        code="event-management",
                        name_vi="Tổ chức sự kiện",
                        name_en="Event Management",
                    ),
                ],
            ),
            TaxonomySector(
                code="logistics-supply-chain",
                name_vi="Logistics & Quản lý chuỗi cung ứng",
                name_en="Logistics & Supply Chain Management",
                specializations=[
                    TaxonomySpecialization(
                        code="transportation-coordination",
                        name_vi="Điều phối vận tải",
                        name_en="Transportation Coordination",
                    ),
                    TaxonomySpecialization(
                        code="warehouse-management",
                        name_vi="Quản lý kho bãi",
                        name_en="Warehouse Management",
                    ),
                    TaxonomySpecialization(
                        code="import-export",
                        name_vi="Xuất nhập khẩu",
                        name_en="Import & Export",
                    ),
                    TaxonomySpecialization(
                        code="supply-chain-optimization",
                        name_vi="Tối ưu chuỗi cung ứng",
                        name_en="Supply Chain Optimization",
                    ),
                ],
            ),
            TaxonomySector(
                code="finance-banking-accounting-hr",
                name_vi="Tài chính, Ngân hàng, Kế toán & Nhân sự",
                name_en="Finance, Banking, Accounting & Human Resources",
                specializations=[
                    TaxonomySpecialization(
                        code="financial-management",
                        name_vi="Quản trị tài chính",
                        name_en="Financial Management",
                    ),
                    TaxonomySpecialization(
                        code="investment",
                        name_vi="Đầu tư",
                        name_en="Investment",
                    ),
                    TaxonomySpecialization(
                        code="auditing",
                        name_vi="Kiểm toán",
                        name_en="Auditing",
                    ),
                    TaxonomySpecialization(
                        code="insurance",
                        name_vi="Bảo hiểm",
                        name_en="Insurance",
                    ),
                    TaxonomySpecialization(
                        code="human-resources-management",
                        name_vi="Quản trị nguồn nhân lực",
                        name_en="Human Resources Management",
                    ),
                ],
            ),
        ],
    ),
    TaxonomyGroup(
        code="engineering-manufacturing-construction",
        name_vi="Kỹ thuật, Sản xuất & Xây dựng",
        name_en="Engineering, Manufacturing & Construction",
        sectors=[
            TaxonomySector(
                code="mechanical-automotive-automation",
                name_vi="Cơ khí, Ô tô & Tự động hóa",
                name_en="Mechanical, Automotive & Automation",
                specializations=[
                    TaxonomySpecialization(
                        code="automotive-engineering",
                        name_vi="Kỹ thuật ô tô",
                        name_en="Automotive Engineering",
                    ),
                    TaxonomySpecialization(
                        code="mechanical-manufacturing",
                        name_vi="Chế tạo máy",
                        name_en="Mechanical Manufacturing",
                    ),
                    TaxonomySpecialization(
                        code="production-line-operations",
                        name_vi="Vận hành dây chuyền",
                        name_en="Production Line Operations",
                    ),
                    TaxonomySpecialization(
                        code="industrial-production-systems",
                        name_vi="Hệ thống sản xuất công nghiệp",
                        name_en="Industrial Production Systems (OT/SCADA)",
                    ),
                ],
            ),
            TaxonomySector(
                code="architecture-construction-environment",
                name_vi="Kiến trúc, Xây dựng & Môi trường",
                name_en="Architecture, Construction & Environment",
                specializations=[
                    TaxonomySpecialization(
                        code="architectural-design",
                        name_vi="Thiết kế kiến trúc",
                        name_en="Architectural Design",
                    ),
                    TaxonomySpecialization(
                        code="civil-construction",
                        name_vi="Thi công xây dựng",
                        name_en="Civil Construction",
                    ),
                    TaxonomySpecialization(
                        code="construction-project-management",
                        name_vi="Quản lý dự án",
                        name_en="Construction Project Management",
                    ),
                    TaxonomySpecialization(
                        code="environmental-engineering",
                        name_vi="Kỹ thuật môi trường",
                        name_en="Environmental Engineering",
                    ),
                ],
            ),
            TaxonomySector(
                code="agriculture-forestry-fisheries-biotech",
                name_vi="Nông, Lâm, Thủy sản & Công nghệ sinh học",
                name_en="Agriculture, Forestry, Fisheries & Biotechnology",
                specializations=[
                    TaxonomySpecialization(
                        code="modern-agriculture",
                        name_vi="Sản xuất nông nghiệp hiện đại",
                        name_en="Modern Agricultural Production",
                    ),
                    TaxonomySpecialization(
                        code="food-processing",
                        name_vi="Chế biến thực phẩm",
                        name_en="Food Processing",
                    ),
                    TaxonomySpecialization(
                        code="biotechnology",
                        name_vi="Công nghệ sinh học",
                        name_en="Biotechnology",
                    ),
                ],
            ),
        ],
    ),
    TaxonomyGroup(
        code="health-education-services",
        name_vi="Sức khỏe, Giáo dục & Dịch vụ",
        name_en="Healthcare, Education & Services",
        sectors=[
            TaxonomySector(
                code="healthcare-pharmacy-wellness",
                name_vi="Y tế, Dược & Chăm sóc sức khỏe",
                name_en="Healthcare, Pharmacy & Wellness",
                specializations=[
                    TaxonomySpecialization(
                        code="physician",
                        name_vi="Bác sĩ",
                        name_en="Physician",
                    ),
                    TaxonomySpecialization(
                        code="pharmacist",
                        name_vi="Dược sĩ",
                        name_en="Pharmacist",
                    ),
                    TaxonomySpecialization(
                        code="nursing",
                        name_vi="Điều dưỡng",
                        name_en="Nursing",
                    ),
                    TaxonomySpecialization(
                        code="clinical-laboratory",
                        name_vi="Xét nghiệm",
                        name_en="Clinical Laboratory",
                    ),
                    TaxonomySpecialization(
                        code="medical-technology",
                        name_vi="Công nghệ y tế",
                        name_en="Medical Technology (MedTech)",
                    ),
                    TaxonomySpecialization(
                        code="beauty-aesthetics",
                        name_vi="Làm đẹp – Thẩm mỹ",
                        name_en="Beauty & Aesthetics",
                    ),
                ],
            ),
            TaxonomySector(
                code="education-training-languages",
                name_vi="Sư phạm, Giáo dục & Ngôn ngữ",
                name_en="Education, Training & Languages",
                specializations=[
                    TaxonomySpecialization(
                        code="school-teaching",
                        name_vi="Giảng dạy các cấp",
                        name_en="K-12 & Higher Education Teaching",
                    ),
                    TaxonomySpecialization(
                        code="skills-training",
                        name_vi="Đào tạo kỹ năng",
                        name_en="Skills Training & Coaching",
                    ),
                    TaxonomySpecialization(
                        code="translation-interpretation",
                        name_vi="Biên phiên dịch",
                        name_en="Translation & Interpretation",
                    ),
                    TaxonomySpecialization(
                        code="foreign-languages",
                        name_vi="Ngoại ngữ",
                        name_en="Foreign Languages",
                    ),
                ],
            ),
            TaxonomySector(
                code="hospitality-tourism-culinary",
                name_vi="Du lịch, Nhà hàng, Khách sạn & Ẩm thực",
                name_en="Hospitality, Tourism & Culinary",
                specializations=[
                    TaxonomySpecialization(
                        code="travel-management",
                        name_vi="Quản trị lữ hành",
                        name_en="Travel Management",
                    ),
                    TaxonomySpecialization(
                        code="hotel-lodging",
                        name_vi="Lưu trú",
                        name_en="Hotel & Lodging Management",
                    ),
                    TaxonomySpecialization(
                        code="food-beverage-service",
                        name_vi="Dịch vụ ăn uống",
                        name_en="Food & Beverage Service",
                    ),
                    TaxonomySpecialization(
                        code="hospitality-events",
                        name_vi="Sự kiện (Du lịch & Khách sạn)",
                        name_en="Hospitality Events",
                    ),
                ],
            ),
            TaxonomySector(
                code="law-admin-psychology-social",
                name_vi="Luật, Hành chính, Tâm lý & Khoa học xã hội",
                name_en="Law, Administration, Psychology & Social Sciences",
                specializations=[
                    TaxonomySpecialization(
                        code="legal-compliance",
                        name_vi="Pháp lý",
                        name_en="Legal & Compliance",
                    ),
                    TaxonomySpecialization(
                        code="office-administration",
                        name_vi="Hành chính văn phòng",
                        name_en="Office Administration",
                    ),
                    TaxonomySpecialization(
                        code="psychology",
                        name_vi="Tâm lý học",
                        name_en="Psychology",
                    ),
                    TaxonomySpecialization(
                        code="journalism",
                        name_vi="Báo chí",
                        name_en="Journalism & Media",
                    ),
                    TaxonomySpecialization(
                        code="social-work",
                        name_vi="Công tác xã hội",
                        name_en="Social Work",
                    ),
                ],
            ),
        ],
    ),
)

_GROUP_BY_CODE: dict[str, TaxonomyGroup] = {g.code: g for g in CAREER_TAXONOMY_TREE}
_SECTOR_BY_CODE: dict[str, tuple[TaxonomyGroup, TaxonomySector]] = {
    s.code: (g, s) for g in CAREER_TAXONOMY_TREE for s in g.sectors
}
_SPEC_BY_CODE: dict[str, tuple[TaxonomyGroup, TaxonomySector, TaxonomySpecialization]] = {
    sp.code: (g, s, sp) for g in CAREER_TAXONOMY_TREE for s in g.sectors for sp in s.specializations
}


def validate_taxonomy_codes(
    group_code: str | None,
    sector_code: str | None,
    spec_code: str | None,
) -> tuple[str | None, str | None, str | None]:
    """Validate 3-level hierarchy consistency and return normalized codes."""
    g = group_code.strip() if group_code and group_code.strip() else None
    s = sector_code.strip() if sector_code and sector_code.strip() else None
    sp = spec_code.strip() if spec_code and spec_code.strip() else None

    if sp is not None:
        if sp not in _SPEC_BY_CODE:
            raise ValueError(f"Unknown specialization_code: '{sp}'.")
        expected_g, expected_s, _ = _SPEC_BY_CODE[sp]
        if s is not None and s != expected_s.code:
            raise ValueError(
                f"specialization_code '{sp}' does not belong to industry_sector_code '{s}'."
            )
        if g is not None and g != expected_g.code:
            raise ValueError(
                f"specialization_code '{sp}' does not belong to industry_group_code '{g}'."
            )
        return expected_g.code, expected_s.code, sp

    if s is not None:
        if s not in _SECTOR_BY_CODE:
            raise ValueError(f"Unknown industry_sector_code: '{s}'.")
        expected_g, _ = _SECTOR_BY_CODE[s]
        if g is not None and g != expected_g.code:
            raise ValueError(
                f"industry_sector_code '{s}' does not belong to industry_group_code '{g}'."
            )
        return expected_g.code, s, None

    if g is not None and g not in _GROUP_BY_CODE:
        raise ValueError(f"Unknown industry_group_code: '{g}'.")

    return g, None, None


def format_taxonomy_path(
    group_code: str | None,
    sector_code: str | None,
    spec_code: str | None,
    *,
    language: OutputLanguage = OutputLanguage.VI,
) -> str | None:
    """Format human-readable 3-level breadcrumb path for AI prompts and metadata."""
    parts: list[str] = []
    if group_code and group_code in _GROUP_BY_CODE:
        grp = _GROUP_BY_CODE[group_code]
        parts.append(grp.name_en if language == OutputLanguage.EN else grp.name_vi)
    if sector_code and sector_code in _SECTOR_BY_CODE:
        _, sec = _SECTOR_BY_CODE[sector_code]
        parts.append(sec.name_en if language == OutputLanguage.EN else sec.name_vi)
    if spec_code and spec_code in _SPEC_BY_CODE:
        _, _, sp = _SPEC_BY_CODE[spec_code]
        parts.append(sp.name_en if language == OutputLanguage.EN else sp.name_vi)
    return " / ".join(parts) if parts else None


def derive_legacy_user_class(
    group_code: str | None,
    sector_code: str | None = None,
    spec_code: str | None = None,
) -> str:
    """Map 3-level career taxonomy codes to a backward-compatible legacy user_class enum."""
    if sector_code == "ai-data-science" or spec_code in {"data-analytics", "ai-modeling"}:
        return "data_analyst"
    if spec_code in {"systems-administration", "network-infrastructure", "technical-operations"}:
        return "it_support"
    if sector_code == "mechanical-automotive-automation":
        return "ot_engineer"
    if group_code in {"business-marketing-supply-chain", "healthcare-education-services"}:
        return "it_manager"
    return "engineer"


def get_taxonomy_tree_payload() -> list[dict[str, object]]:
    return [group.model_dump(mode="json") for group in CAREER_TAXONOMY_TREE]
