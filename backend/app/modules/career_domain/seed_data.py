"""Draft, unverified cross-industry reference configurations (7 Wave 1 test personas).

IMPORTANT: Every seed entry is strictly marked `status="draft"` and
`verification_status="unverified"`. No occupation is ever auto-marked Verified
without authoritative sources and two-person approval.
"""

from typing import Any

DRAFT_OCCUPATION_CONFIGS: list[dict[str, Any]] = [
    {
        "code": "general-laborer",
        "name_vi": "Lao động phổ thông / Công nhân vận hành",
        "name_en": "General Laborer / Operations Worker",
        "summary_vi": (
            "Nhóm công việc thực hành trực tiếp không yêu cầu bằng đại học; "
            "ưu tiên an toàn lao động, kỷ luật và tay nghề thực tế."
        ),
        "summary_en": (
            "Hands-on operational work requiring no university degree; "
            "prioritizes workplace safety, reliability, and practical skills."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": False,
            "show_linkedin": False,
            "require_university": False,
            "cv_template": "practical_simple",
            "evaluation_mode": "practical_readiness",
            "salary_data_available": False,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Mức độ sẵn sàng nhận việc",
            "primary_metric_en": "Job Readiness Score",
            "use_ats_as_primary": False,
        },
        "glossary_json": ["5S", "ATVSLĐ", "Ca kíp", "Vận hành dây chuyền"],
    },
    {
        "code": "ot-technician",
        "name_vi": "Kỹ thuật viên OT / Tự động hóa nhà máy",
        "name_en": "OT / Industrial Automation Technician",
        "summary_vi": (
            "Bảo trì, vận hành PLC, SCADA và hệ thống sản xuất công nghiệp; "
            "hỗ trợ nhánh chuyên gia kỹ thuật độc lập (IC) hoặc giám sát."
        ),
        "summary_en": (
            "Maintains PLC, SCADA, and industrial production systems; "
            "supports both Specialist (IC) and Supervisor tracks."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": False,
            "show_linkedin": True,
            "require_university": False,
            "cv_template": "technical_craft",
            "evaluation_mode": "technical_practical",
            "salary_data_available": False,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Năng lực kỹ thuật thực hành",
            "primary_metric_en": "Practical Technical Readiness",
            "use_ats_as_primary": False,
        },
        "glossary_json": ["PLC", "SCADA", "HMI", "Bảo trì phòng ngừa", "ISO 9001"],
    },
    {
        "code": "sales-executive",
        "name_vi": "Nhân viên Kinh doanh / Tư vấn bán hàng",
        "name_en": "Sales Executive / Commercial Representative",
        "summary_vi": (
            "Phát triển khách hàng, đàm phán và đạt chỉ tiêu doanh số; "
            "ưu tiên minh chứng kết quả KPI thay vì chứng chỉ công nghệ."
        ),
        "summary_en": (
            "Customer acquisition, negotiation, and revenue targets; "
            "prioritizes measurable commercial KPIs."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": False,
            "show_linkedin": True,
            "require_university": False,
            "cv_template": "commercial_kpi",
            "evaluation_mode": "kpi_commercial",
            "salary_data_available": False,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Mức độ thuyết phục hồ sơ kinh doanh",
            "primary_metric_en": "Commercial Impact Score",
            "use_ats_as_primary": False,
        },
        "glossary_json": ["B2B", "B2C", "CRM", "Doanh số", "Tỉ lệ chốt đơn"],
    },
    {
        "code": "registered-nurse",
        "name_vi": "Điều dưỡng viên",
        "name_en": "Registered Nurse",
        "summary_vi": (
            "Chăm sóc bệnh nhân, tuân thủ quy trình y khoa và yêu cầu "
            "chứng chỉ hành nghề khám chữa bệnh theo quy định pháp luật."
        ),
        "summary_en": (
            "Patient care and clinical protocols requiring verified "
            "healthcare practice licensure."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": True,
        "profile_config_json": {
            "show_github": False,
            "show_linkedin": False,
            "require_university": False,
            "require_license_section": True,
            "cv_template": "clinical_regulated",
            "evaluation_mode": "clinical_regulatory",
            "salary_data_available": False,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Mức độ đáp ứng tiêu chuẩn hành nghề",
            "primary_metric_en": "Clinical & Licensing Readiness",
            "use_ats_as_primary": False,
        },
        "glossary_json": ["Chứng chỉ hành nghề", "Kiểm soát nhiễm khuẩn", "Hồ sơ bệnh án"],
    },
    {
        "code": "school-teacher",
        "name_vi": "Giáo viên / Giảng viên",
        "name_en": "Teacher / Educator",
        "summary_vi": (
            "Giảng dạy, xây dựng giáo án và đánh giá người học; "
            "cần chứng chỉ nghiệp vụ sư phạm và bằng cấp phù hợp bậc học."
        ),
        "summary_en": (
            "Instruction, curriculum design, and learner assessment "
            "requiring pedagogical credentials."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": True,
        "profile_config_json": {
            "show_github": False,
            "show_linkedin": False,
            "require_university": True,
            "require_license_section": True,
            "cv_template": "academic_education",
            "evaluation_mode": "pedagogical_regulatory",
            "salary_data_available": False,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Mức độ hoàn thiện hồ sơ sư phạm",
            "primary_metric_en": "Pedagogical Readiness Score",
            "use_ats_as_primary": False,
        },
        "glossary_json": ["Nghiệp vụ sư phạm", "Giáo án", "Chuẩn đầu ra"],
    },
    {
        "code": "culinary-chef",
        "name_vi": "Đầu bếp / Kỹ thuật chế biến món ăn",
        "name_en": "Chef / Culinary Specialist",
        "summary_vi": (
            "Chế biến thực phẩm, quản lý bếp và an toàn vệ sinh thực phẩm "
            "(VSATTP); đánh giá bằng tay nghề và thực đơn thực tế."
        ),
        "summary_en": (
            "Food preparation, kitchen operations, and food safety compliance "
            "evaluated via practical craft."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": True,
        "profile_config_json": {
            "show_github": False,
            "show_linkedin": False,
            "require_university": False,
            "require_license_section": True,
            "cv_template": "craft_portfolio",
            "evaluation_mode": "practical_portfolio",
            "salary_data_available": False,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Đánh giá tay nghề & VSATTP",
            "primary_metric_en": "Culinary Craft & Safety Readiness",
            "use_ats_as_primary": False,
        },
        "glossary_json": ["VSATTP", "HACCP", "Food Cost", "Bếp nóng / Bếp lạnh"],
    },
    {
        "code": "student-entry",
        "name_vi": "Sinh viên / Người mới tốt nghiệp chưa có kinh nghiệm",
        "name_en": "Student / Fresh Graduate (No Prior Experience)",
        "summary_vi": (
            "Tập trung vào dự án học tập, hoạt động ngoại khóa, kỹ năng nền tảng "
            "và định hướng bước đầu vào thị trường lao động."
        ),
        "summary_en": (
            "Focuses on coursework projects, extracurriculars, foundational "
            "skills, and first-job readiness."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": False,
            "show_linkedin": True,
            "require_university": False,
            "cv_template": "entry_potential",
            "evaluation_mode": "potential_entry",
            "salary_data_available": False,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Điểm sẵn sàng thực tập / việc đầu tiên",
            "primary_metric_en": "First-Job Readiness Score",
            "use_ats_as_primary": False,
        },
        "glossary_json": ["Thực tập", "Dự án môn học", "Kỹ năng mềm"],
    },
    {
        "code": "it-systems-specialist",
        "name_vi": "Chuyên viên Quản trị Hệ thống & Hạ tầng CNTT",
        "name_en": "IT Systems & Infrastructure Specialist",
        "summary_vi": (
            "Quản trị máy chủ, mạng doanh nghiệp, Microsoft 365, bảo mật đầu cuối "
            "và vận hành kỹ thuật IT/OT."
        ),
        "summary_en": (
            "Manages enterprise servers, networks, Microsoft 365, endpoint security, "
            "and IT/OT technical operations."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": True,
            "show_linkedin": True,
            "require_university": False,
            "cv_template": "ats_tech",
            "evaluation_mode": "ats_standard",
            "salary_data_available": True,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Điểm ATS & Năng lực Hạ tầng CNTT",
            "primary_metric_en": "ATS & IT Infrastructure Readiness",
            "use_ats_as_primary": True,
        },
        "glossary_json": ["Active Directory", "Microsoft 365", "ITIL", "Firewall", "Cloud"],
    },
    {
        "code": "it-manager-director",
        "name_vi": "Quản lý / Giám đốc Công nghệ Thông tin (IT Manager / Director)",
        "name_en": "IT Manager / IT Director",
        "summary_vi": (
            "Hoạch định chiến lược CNTT, quản trị ngân sách, đội ngũ vận hành, "
            "an toàn thông tin và chuyển đổi số doanh nghiệp."
        ),
        "summary_en": (
            "Leads IT strategy, budgets, operations teams, cybersecurity governance, "
            "and enterprise digital transformation."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": True,
            "show_linkedin": True,
            "require_university": False,
            "cv_template": "executive_leadership",
            "evaluation_mode": "ats_standard",
            "salary_data_available": True,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Điểm ATS & Năng lực Quản trị CNTT",
            "primary_metric_en": "ATS & IT Leadership Readiness",
            "use_ats_as_primary": True,
        },
        "glossary_json": [
            "IT Governance",
            "ISO 27001",
            "ITIL",
            "Budgeting",
            "Digital Transformation",
        ],
    },
    {
        "code": "software-engineer",
        "name_vi": "Kỹ sư Phần mềm (Software Engineer)",
        "name_en": "Software Engineer",
        "summary_vi": (
            "Thiết kế, phát triển, kiểm thử và vận hành ứng dụng phần mềm web, mobile và backend."
        ),
        "summary_en": (
            "Designs, builds, tests, and operates web, mobile, and backend software systems."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": True,
            "show_linkedin": True,
            "require_university": False,
            "cv_template": "ats_tech",
            "evaluation_mode": "ats_standard",
            "salary_data_available": True,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Điểm ATS & Năng lực Kỹ thuật Phần mềm",
            "primary_metric_en": "ATS & Software Engineering Score",
            "use_ats_as_primary": True,
        },
        "glossary_json": ["System Design", "CI/CD", "API", "Testing", "Cloud Native"],
    },
    {
        "code": "data-analyst",
        "name_vi": "Chuyên viên Phân tích Dữ liệu (Data Analyst)",
        "name_en": "Data Analyst",
        "summary_vi": (
            "Phân tích dữ liệu kinh doanh, xây dựng dashboard BI và hỗ trợ "
            "ra quyết định bằng số liệu."
        ),
        "summary_en": (
            "Analyzes business data, builds BI dashboards, and drives data-informed decisions."
        ),
        "status": "draft",
        "verification_status": "unverified",
        "is_regulated": False,
        "profile_config_json": {
            "show_github": True,
            "show_linkedin": True,
            "require_university": False,
            "cv_template": "ats_tech",
            "evaluation_mode": "ats_standard",
            "salary_data_available": True,
        },
        "rubric_config_json": {
            "primary_metric_vi": "Điểm ATS & Năng lực Phân tích Dữ liệu",
            "primary_metric_en": "ATS & Data Analytics Score",
            "use_ats_as_primary": True,
        },
        "glossary_json": ["SQL", "Power BI", "Python", "ETL", "KPI Dashboard"],
    },
]

DEFAULT_JOB_LEVELS: list[dict[str, Any]] = [
    {
        "code": "entry_unskilled",
        "name_vi": "Chưa có tay nghề / Mới vào nghề",
        "name_en": "Entry / Unskilled",
        "rank_order": 1,
        "skill_stage": "entry_unskilled",
    },
    {
        "code": "skilled_worker",
        "name_vi": "Lao động có tay nghề / Thợ lành nghề",
        "name_en": "Skilled Worker / Craftsperson",
        "rank_order": 2,
        "skill_stage": "skilled_worker",
    },
    {
        "code": "junior",
        "name_vi": "Nhân viên / Trợ lý / Junior",
        "name_en": "Junior / Assistant",
        "rank_order": 3,
        "skill_stage": "junior",
    },
    {
        "code": "mid",
        "name_vi": "Chuyên viên / Kỹ sư / Mid-level",
        "name_en": "Specialist / Mid-level",
        "rank_order": 4,
        "skill_stage": "mid",
    },
    {
        "code": "senior",
        "name_vi": "Chuyên gia / Senior (IC)",
        "name_en": "Senior / Principal Specialist (IC)",
        "rank_order": 5,
        "skill_stage": "senior",
    },
    {
        "code": "lead",
        "name_vi": "Trưởng nhóm / Giám sát",
        "name_en": "Team Lead / Supervisor",
        "rank_order": 6,
        "skill_stage": "lead",
    },
    {
        "code": "manager",
        "name_vi": "Trưởng phòng / Quản lý",
        "name_en": "Manager / Department Head",
        "rank_order": 7,
        "skill_stage": "manager",
    },
    {
        "code": "director",
        "name_vi": "Giám đốc khối",
        "name_en": "Director",
        "rank_order": 8,
        "skill_stage": "director",
    },
    {
        "code": "executive",
        "name_vi": "Ban Điều hành / Lãnh đạo cấp cao",
        "name_en": "Executive / C-Level",
        "rank_order": 9,
        "skill_stage": "executive",
    },
]

DEFAULT_JOB_ROLES: list[dict[str, Any]] = [
    {
        "code": "craft_practitioner",
        "name_vi": "Chuyên môn thực hành / Tay nghề",
        "name_en": "Hands-on Craft / Operations",
        "career_track": "craft",
    },
    {
        "code": "individual_contributor",
        "name_vi": "Chuyên gia độc lập (IC)",
        "name_en": "Individual Contributor (IC)",
        "career_track": "ic",
    },
    {
        "code": "people_manager",
        "name_vi": "Quản lý đội ngũ / Lãnh đạo",
        "name_en": "People Manager / Leadership",
        "career_track": "management",
    },
    {
        "code": "academic_educator",
        "name_vi": "Giảng dạy / Nghiên cứu",
        "name_en": "Educator / Academic",
        "career_track": "academic",
    },
    {
        "code": "independent_owner",
        "name_vi": "Tự doanh / Khởi nghiệp nghề",
        "name_en": "Self-Employed / Independent Owner",
        "career_track": "entrepreneurial",
    },
]
