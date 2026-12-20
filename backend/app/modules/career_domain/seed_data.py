# ruff: noqa: E501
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
    # IT / OT / Infrastructure / Cybersecurity
    {
        "code": "it-support-specialist",
        "name_vi": "Chuyên viên Hỗ trợ CNTT",
        "name_en": "IT Support Specialist",
        "career_track": "ic",
        "description_vi": "Vận hành Helpdesk, hỗ trợ người dùng cuối, thiết bị và tài khoản doanh nghiệp.",
        "description_en": "Operates helpdesk, end-user devices, and enterprise accounts.",
        "occupation_codes": ["it-manager-director", "software-engineer"],
    },
    {
        "code": "it-specialist",
        "name_vi": "Chuyên viên Công nghệ Thông tin",
        "name_en": "IT Specialist",
        "career_track": "ic",
        "description_vi": "Quản trị hệ thống mạng, máy chủ, Microsoft 365 và hạ tầng CNTT doanh nghiệp.",
        "description_en": "Administers enterprise networks, servers, Microsoft 365, and IT infrastructure.",
        "occupation_codes": ["it-manager-director", "ot-technician"],
    },
    {
        "code": "it-infrastructure-security-engineer",
        "name_vi": "Kỹ sư Hạ tầng & An ninh mạng",
        "name_en": "IT Infrastructure & Cloud Security Engineer",
        "career_track": "ic",
        "description_vi": "Thiết kế, vận hành hạ tầng mạng, bảo mật hệ thống, Zero Trust và điện toán đám mây.",
        "description_en": "Designs and secures enterprise networks, cloud infrastructure, and Zero Trust controls.",
        "occupation_codes": ["it-manager-director", "software-engineer"],
    },
    {
        "code": "it-team-lead",
        "name_vi": "Trưởng nhóm CNTT",
        "name_en": "IT Team Lead",
        "career_track": "management",
        "description_vi": "Điều phối nhóm vận hành CNTT, quản lý SLA và phân bổ nguồn lực kỹ thuật.",
        "description_en": "Leads IT operations engineers, manages SLAs, and coordinates technical delivery.",
        "occupation_codes": ["it-manager-director"],
    },
    {
        "code": "it-manager",
        "name_vi": "Trưởng phòng Công nghệ Thông tin",
        "name_en": "IT Manager",
        "career_track": "management",
        "description_vi": "Quản lý toàn diện hạ tầng, ngân sách CNTT, bảo mật và đội ngũ kỹ thuật.",
        "description_en": "Manages IT infrastructure, budget, cybersecurity, and engineering teams.",
        "occupation_codes": ["it-manager-director"],
    },
    {
        "code": "it-director",
        "name_vi": "Giám đốc Công nghệ Thông tin (IT Director)",
        "name_en": "IT Director",
        "career_track": "management",
        "description_vi": "Hoạch định chiến lược chuyển đổi số, quản trị rủi ro CNTT và lãnh đạo khối công nghệ.",
        "description_en": "Leads digital transformation strategy, IT governance, and enterprise technology.",
        "occupation_codes": ["it-manager-director"],
    },
    {
        "code": "chief-technology-officer",
        "name_vi": "Giám đốc Công nghệ (CTO)",
        "name_en": "Chief Technology Officer (CTO)",
        "career_track": "management",
        "description_vi": "Lãnh đạo kiến trúc công nghệ cấp điều hành, đổi mới sản phẩm và chiến lược dài hạn.",
        "description_en": "Executive technology leadership overseeing architecture, innovation, and roadmap.",
        "occupation_codes": ["it-manager-director", "software-engineer"],
    },
    # OT / Industrial Automation / Manufacturing
    {
        "code": "ot-automation-technician",
        "name_vi": "Kỹ thuật viên OT / Tự động hóa",
        "name_en": "OT / Automation Technician",
        "career_track": "craft",
        "description_vi": "Bảo trì, vận hành PLC, SCADA, HMI và hệ thống dây chuyền sản xuất công nghiệp.",
        "description_en": "Maintains PLC, SCADA, HMI, and industrial manufacturing automation lines.",
        "occupation_codes": ["ot-technician", "it-manager-director"],
    },
    {
        "code": "automation-engineer",
        "name_vi": "Kỹ sư Tự động hóa",
        "name_en": "Automation Engineer",
        "career_track": "ic",
        "description_vi": "Thiết kế, lập trình điều khiển PLC/SCADA và tối ưu hóa dây chuyền nhà máy.",
        "description_en": "Designs PLC/SCADA control systems and optimizes factory production lines.",
        "occupation_codes": ["ot-technician"],
    },
    {
        "code": "maintenance-supervisor",
        "name_vi": "Giám sát Bảo trì / Kỹ thuật nhà máy",
        "name_en": "Maintenance & Plant Supervisor",
        "career_track": "management",
        "description_vi": "Quản lý kế hoạch bảo trì phòng ngừa, an toàn thiết bị và đội kỹ thuật ca kíp.",
        "description_en": "Supervises preventive maintenance, equipment safety, and shift engineering teams.",
        "occupation_codes": ["ot-technician", "general-laborer"],
    },
    # Software & Data / AI
    {
        "code": "software-developer",
        "name_vi": "Lập trình viên Phần mềm",
        "name_en": "Software Developer",
        "career_track": "ic",
        "description_vi": "Phát triển, kiểm thử và bảo trì ứng dụng web, di động hoặc hệ thống backend.",
        "description_en": "Builds, tests, and maintains web, mobile, and backend software applications.",
        "occupation_codes": ["software-engineer"],
    },
    {
        "code": "senior-software-engineer",
        "name_vi": "Kỹ sư Phần mềm Cao cấp",
        "name_en": "Senior Software Engineer",
        "career_track": "ic",
        "description_vi": "Thiết kế kiến trúc module phức tạp, tối ưu hiệu năng và hướng dẫn kỹ sư trẻ.",
        "description_en": "Designs scalable software systems, optimizes performance, and mentors engineers.",
        "occupation_codes": ["software-engineer"],
    },
    {
        "code": "solution-architect",
        "name_vi": "Kiến trúc sư Giải pháp",
        "name_en": "Solution Architect",
        "career_track": "ic",
        "description_vi": "Thiết kế kiến trúc hệ thống tổng thể, tích hợp nền tảng và tiêu chuẩn kỹ thuật.",
        "description_en": "Architects end-to-end enterprise solutions, cloud topologies, and integrations.",
        "occupation_codes": ["software-engineer", "it-manager-director"],
    },
    {
        "code": "data-analyst",
        "name_vi": "Chuyên viên Phân tích Dữ liệu",
        "name_en": "Data Analyst",
        "career_track": "ic",
        "description_vi": "Xây dựng dashboard BI, phân tích SQL và chuyển hóa dữ liệu thành quyết định kinh doanh.",
        "description_en": "Builds BI dashboards, runs SQL analysis, and translates data into business insights.",
        "occupation_codes": ["data-analyst"],
    },
    {
        "code": "data-engineer",
        "name_vi": "Kỹ sư Dữ liệu",
        "name_en": "Data Engineer",
        "career_track": "ic",
        "description_vi": "Thiết kế đường ống ETL/ELT, kho dữ liệu và nền tảng phân tích quy mô lớn.",
        "description_en": "Builds ETL/ELT pipelines, data warehouses, and scalable analytics platforms.",
        "occupation_codes": ["data-analyst", "software-engineer"],
    },
    {
        "code": "data-ai-manager",
        "name_vi": "Trưởng phòng Dữ liệu & AI",
        "name_en": "Data & AI Manager",
        "career_track": "management",
        "description_vi": "Dẫn dắt đội ngũ phân tích dữ liệu, khoa học dữ liệu và triển khai AI doanh nghiệp.",
        "description_en": "Leads data analytics, data science, and enterprise AI delivery teams.",
        "occupation_codes": ["data-analyst", "it-manager-director"],
    },
    # Sales / Marketing / Business / Finance
    {
        "code": "sales-executive",
        "name_vi": "Nhân viên Kinh doanh",
        "name_en": "Sales Executive",
        "career_track": "ic",
        "description_vi": "Tìm kiếm khách hàng, tư vấn giải pháp, đàm phán và hoàn thành chỉ tiêu doanh số.",
        "description_en": "Acquires customers, negotiates proposals, and achieves commercial revenue quotas.",
        "occupation_codes": ["sales-executive"],
    },
    {
        "code": "sales-team-lead",
        "name_vi": "Trưởng nhóm Kinh doanh",
        "name_en": "Sales Team Lead",
        "career_track": "management",
        "description_vi": "Huấn luyện đội ngũ kinh doanh, theo dõi CRM pipeline và đảm bảo KPI doanh thu.",
        "description_en": "Coaches sales reps, manages CRM pipeline, and drives team revenue KPIs.",
        "occupation_codes": ["sales-executive"],
    },
    {
        "code": "sales-director",
        "name_vi": "Giám đốc Kinh doanh",
        "name_en": "Sales Director",
        "career_track": "management",
        "description_vi": "Xây dựng chiến lược tăng trưởng thị trường, kênh phân phối và mục tiêu doanh thu toàn công ty.",
        "description_en": "Directs market expansion strategy, sales channels, and company-wide revenue goals.",
        "occupation_codes": ["sales-executive"],
    },
    {
        "code": "digital-marketing-specialist",
        "name_vi": "Chuyên viên Marketing Số",
        "name_en": "Digital Marketing Specialist",
        "career_track": "ic",
        "description_vi": "Triển khai chiến dịch SEO, quảng cáo số, nội dung và tối ưu tỷ lệ chuyển đổi.",
        "description_en": "Executes SEO, performance ads, content campaigns, and conversion optimization.",
        "occupation_codes": ["digital-marketer"],
    },
    {
        "code": "marketing-manager",
        "name_vi": "Trưởng phòng Marketing",
        "name_en": "Marketing Manager",
        "career_track": "management",
        "description_vi": "Lập kế hoạch thương hiệu, ngân sách truyền thông và chiến lược tăng trưởng khách hàng.",
        "description_en": "Leads brand strategy, marketing budgets, and customer acquisition growth.",
        "occupation_codes": ["digital-marketer"],
    },
    {
        "code": "general-accountant",
        "name_vi": "Kế toán tổng hợp",
        "name_en": "General Accountant",
        "career_track": "ic",
        "description_vi": "Hạch toán sổ sách, kê khai thuế và lập báo cáo tài chính tuân thủ chuẩn mực kế toán.",
        "description_en": "Manages general ledger, tax filings, and compliant financial reporting.",
        "occupation_codes": ["accountant-finance"],
    },
    {
        "code": "chief-accountant",
        "name_vi": "Kế toán trưởng",
        "name_en": "Chief Accountant",
        "career_track": "management",
        "description_vi": "Kiểm soát toàn bộ hệ thống kế toán, kiểm toán nội bộ và tuân thủ pháp luật thuế.",
        "description_en": "Oversees accounting operations, internal controls, audits, and tax compliance.",
        "occupation_codes": ["accountant-finance"],
    },
    {
        "code": "chief-financial-officer",
        "name_vi": "Giám đốc Tài chính (CFO)",
        "name_en": "Chief Financial Officer (CFO)",
        "career_track": "management",
        "description_vi": "Hoạch định chiến lược tài chính, dòng tiền, gọi vốn và quản trị rủi ro tài chính.",
        "description_en": "Leads corporate financial strategy, cash flow, capital allocation, and risk.",
        "occupation_codes": ["accountant-finance"],
    },
    # Healthcare / Education / Culinary / Operations
    {
        "code": "registered-nurse",
        "name_vi": "Điều dưỡng viên",
        "name_en": "Registered Nurse",
        "career_track": "ic",
        "description_vi": "Chăm sóc người bệnh, thực hiện y lệnh và tuân thủ quy trình kiểm soát nhiễm khuẩn.",
        "description_en": "Provides clinical patient care, executes treatment plans, and follows safety protocols.",
        "occupation_codes": ["registered-nurse"],
    },
    {
        "code": "head-nurse",
        "name_vi": "Điều dưỡng trưởng",
        "name_en": "Head Nurse",
        "career_track": "management",
        "description_vi": "Điều phối nhân lực điều dưỡng khoa/phòng, giám sát chất lượng chăm sóc và tuân thủ y tế.",
        "description_en": "Leads clinical nursing units, scheduling, care quality, and regulatory compliance.",
        "occupation_codes": ["registered-nurse"],
    },
    {
        "code": "teacher-lecturer",
        "name_vi": "Giáo viên / Giảng viên",
        "name_en": "Teacher / Lecturer",
        "career_track": "academic",
        "description_vi": "Biên soạn giáo án, giảng dạy trực tiếp và đánh giá năng lực học viên.",
        "description_en": "Designs curricula, delivers instruction, and evaluates student learning outcomes.",
        "occupation_codes": ["school-teacher"],
    },
    {
        "code": "academic-department-head",
        "name_vi": "Tổ trưởng Chuyên môn / Trưởng bộ môn",
        "name_en": "Academic Department Head",
        "career_track": "academic",
        "description_vi": "Quản lý chất lượng chương trình đào tạo và phát triển chuyên môn đội ngũ giảng dạy.",
        "description_en": "Oversees curriculum standards and faculty development within a department.",
        "occupation_codes": ["school-teacher"],
    },
    {
        "code": "line-cook-chef",
        "name_vi": "Đầu bếp / Bếp chính",
        "name_en": "Line Cook / Chef",
        "career_track": "craft",
        "description_vi": "Chế biến món ăn theo tiêu chuẩn định lượng, vệ sinh an toàn thực phẩm và tốc độ phục vụ.",
        "description_en": "Prepares dishes to recipe standards while maintaining food safety and kitchen pace.",
        "occupation_codes": ["culinary-chef"],
    },
    {
        "code": "head-chef",
        "name_vi": "Bếp trưởng",
        "name_en": "Head Chef",
        "career_track": "management",
        "description_vi": "Xây dựng thực đơn, kiểm soát định mức nguyên liệu (food cost) và điều hành toàn bộ bếp.",
        "description_en": "Designs menus, controls food cost, and leads overall kitchen operations.",
        "occupation_codes": ["culinary-chef"],
    },
    {
        "code": "operations-worker",
        "name_vi": "Công nhân Vận hành",
        "name_en": "Operations Worker",
        "career_track": "craft",
        "description_vi": "Vận hành máy móc, tuân thủ quy trình 5S, ATVSLĐ và định mức sản xuất theo ca.",
        "description_en": "Operates production machinery following 5S, workplace safety, and shift targets.",
        "occupation_codes": ["general-laborer"],
    },
    {
        "code": "production-supervisor",
        "name_vi": "Tổ trưởng Sản xuất",
        "name_en": "Production Supervisor",
        "career_track": "management",
        "description_vi": "Điều phối ca sản xuất, giám sát chất lượng đầu ra và an toàn lao động tại xưởng.",
        "description_en": "Coordinates production shifts, quality output, and shop-floor safety compliance.",
        "occupation_codes": ["general-laborer", "ot-technician"],
    },
]
