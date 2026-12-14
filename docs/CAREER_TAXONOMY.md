# CareerOS AI — Cấu trúc Cây Ngành nghề Chuẩn 3 Cấp độ (Career Industry Taxonomy)

- **Phiên bản:** v1.0 (Đồng bộ Migration `009_career_taxonomy` & API `GET /api/v1/users/career-taxonomy`)
- **Quy mô phân cấp:** **4 Nhóm ngành lớn (Level 1)** → **14 Ngành nghề (Level 2)** → **59 Chuyên ngành cụ thể (Level 3)**
- **Hỗ trợ ngôn ngữ:** Song ngữ chuẩn **Tiếng Việt (`vi`)** & **English (`en`)**
- **Tương thích ngược MVP 1.0:** Ánh xạ linh hoạt với 5 `user_class` cốt lõi (`it_support`, `ot_engineer`, `data_analyst`, `engineer`, `it_manager`) trong bảng `users`, lưu trữ phân cấp chi tiết tại `user_profiles` (`industry_group_code`, `industry_sector_code`, `specialization_code`).

---

## 1. Sơ đồ Cây Thư mục Ngành nghề 3 Cấp độ

```text
career-taxonomy/
├── tech-data/                                 # [L1] Công nghệ & Dữ liệu (Technology & Data)
│   ├── it-software/                           # [L2] Công nghệ thông tin (IT) & Phần mềm
│   │   ├── software-development               # [L3] Phát triển phần mềm
│   │   ├── systems-administration             # [L3] Quản trị hệ thống
│   │   ├── network-infrastructure             # [L3] Hạ tầng mạng
│   │   └── technical-operations               # [L3] Vận hành kỹ thuật
│   ├── ai-data-science/                       # [L2] Trí tuệ nhân tạo (AI) & Khoa học dữ liệu
│   │   ├── ai-model-engineering               # [L3] Xây dựng mô hình AI
│   │   ├── big-data-analytics                 # [L3] Phân tích dữ liệu lớn (Data Analytics)
│   │   └── process-automation                 # [L3] Tự động hóa quy trình
│   └── cybersecurity-fintech/                 # [L2] An ninh mạng & Công nghệ tài chính (Fintech)
│       ├── information-security               # [L3] Bảo mật thông tin
│       ├── digital-payments                   # [L3] Thanh toán số
│       └── digital-banking                    # [L3] Ngân hàng số
│
├── business-marketing-supply-chain/           # [L1] Kinh doanh, Marketing & Chuỗi cung ứng
│   ├── sales-ecommerce/                       # [L2] Kinh doanh, Bán hàng & Thương mại điện tử
│   │   ├── sales-consulting                   # [L3] Tư vấn bán hàng
│   │   ├── business-development               # [L3] Phát triển thị trường
│   │   ├── affiliate-marketing                # [L3] Affiliate Marketing
│   │   └── omnichannel-sales                  # [L3] Bán hàng đa kênh
│   ├── marketing-digital-media/               # [L2] Marketing & Truyền thông số
│   │   ├── digital-marketing                  # [L3] Digital Marketing
│   │   ├── seo                                # [L3] SEO
│   │   ├── content-creation                   # [L3] Sáng tạo nội dung
│   │   ├── advertising                        # [L3] Quảng cáo
│   │   ├── public-relations                   # [L3] PR
│   │   └── event-management                   # [L3] Tổ chức sự kiện
│   ├── logistics-supply-chain/                # [L2] Logistics & Quản lý chuỗi cung ứng
│   │   ├── transportation-coordination        # [L3] Điều phối vận tải
│   │   ├── warehouse-management               # [L3] Quản lý kho bãi
│   │   ├── import-export                      # [L3] Xuất nhập khẩu
│   │   └── supply-chain-optimization          # [L3] Tối ưu chuỗi cung ứng
│   └── finance-banking-accounting-hr/         # [L2] Tài chính, Ngân hàng, Kế toán & Nhân sự
│       ├── financial-management               # [L3] Quản trị tài chính
│       ├── investment                         # [L3] Đầu tư
│       ├── auditing                           # [L3] Kiểm toán
│       ├── insurance                          # [L3] Bảo hiểm
│       └── human-resources-management         # [L3] Quản trị nguồn nhân lực
│
├── engineering-manufacturing-construction/    # [L1] Kỹ thuật, Sản xuất & Xây dựng
│   ├── mechanical-automotive-automation/      # [L2] Cơ khí, Ô tô & Tự động hóa
│   │   ├── automotive-engineering             # [L3] Kỹ thuật ô tô
│   │   ├── mechanical-manufacturing           # [L3] Chế tạo máy
│   │   ├── production-line-operations         # [L3] Vận hành dây chuyền
│   │   └── industrial-production-systems      # [L3] Hệ thống sản xuất công nghiệp (OT/SCADA)
│   ├── architecture-construction-environment/ # [L2] Kiến trúc, Xây dựng & Môi trường
│   │   ├── architectural-design               # [L3] Thiết kế kiến trúc
│   │   ├── civil-construction                 # [L3] Thi công xây dựng
│   │   ├── construction-project-management    # [L3] Quản lý dự án
│   │   └── environmental-engineering          # [L3] Kỹ thuật môi trường
│   └── agriculture-forestry-fisheries-biotech/# [L2] Nông, Lâm, Thủy sản & Công nghệ sinh học
│       ├── modern-agriculture                 # [L3] Sản xuất nông nghiệp hiện đại
│       ├── food-processing                    # [L3] Chế biến thực phẩm
│       └── biotechnology                      # [L3] Công nghệ sinh học
│
└── health-education-services/                 # [L1] Sức khỏe, Giáo dục & Dịch vụ
    ├── healthcare-pharmacy-wellness/          # [L2] Y tế, Dược & Chăm sóc sức khỏe
    │   ├── physician                          # [L3] Bác sĩ
    │   ├── pharmacist                         # [L3] Dược sĩ
    │   ├── nursing                            # [L3] Điều dưỡng
    │   ├── clinical-laboratory                # [L3] Xét nghiệm
    │   ├── medical-technology                 # [L3] Công nghệ y tế
    │   └── beauty-aesthetics                  # [L3] Làm đẹp – Thẩm mỹ
    ├── education-training-languages/          # [L2] Sư phạm, Giáo dục & Ngôn ngữ
    │   ├── school-teaching                    # [L3] Giảng dạy các cấp
    │   ├── skills-training                    # [L3] Đào tạo kỹ năng
    │   ├── translation-interpretation         # [L3] Biên phiên dịch
    │   └── foreign-languages                  # [L3] Ngoại ngữ
    ├── hospitality-tourism-culinary/          # [L2] Du lịch, Nhà hàng, Khách sạn & Ẩm thực
    │   ├── travel-management                  # [L3] Quản trị lữ hành
    │   ├── hotel-lodging                      # [L3] Lưu trú
    │   ├── food-beverage-service              # [L3] Dịch vụ ăn uống
    │   └── hospitality-events                 # [L3] Sự kiện (Du lịch/Khách sạn)
    └── law-admin-psychology-social/           # [L2] Luật, Hành chính, Tâm lý & Khoa học xã hội
        ├── legal-compliance                   # [L3] Pháp lý
        ├── office-administration              # [L3] Hành chính văn phòng
        ├── psychology                         # [L3] Tâm lý học
        ├── journalism                         # [L3] Báo chí
        └── social-work                        # [L3] Công tác xã hội
```

---

## 2. Bảng Tổng hợp Song ngữ (4 Nhóm → 14 Ngành → 59 Chuyên ngành)

| # | Cấp 1 (`industry_group_code`) | Cấp 2 (`industry_sector_code`) | Số chuyên ngành (Cấp 3) | Nhóm `user_class` gợi ý |
| :--- | :--- | :--- | :---: | :--- |
| 1 | `tech-data` — Công nghệ & Dữ liệu | `it-software` — Công nghệ thông tin (IT) & Phần mềm | 4 | `engineer` / `it_support` |
| 2 | `tech-data` — Công nghệ & Dữ liệu | `ai-data-science` — Trí tuệ nhân tạo (AI) & Khoa học dữ liệu | 3 | `data_analyst` / `engineer` |
| 3 | `tech-data` — Công nghệ & Dữ liệu | `cybersecurity-fintech` — An ninh mạng & Công nghệ tài chính (Fintech) | 3 | `engineer` / `it_manager` |
| 4 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `sales-ecommerce` — Kinh doanh, Bán hàng & Thương mại điện tử | 4 | `it_manager` |
| 5 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `marketing-digital-media` — Marketing & Truyền thông số | 6 | `data_analyst` / `it_manager` |
| 6 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `logistics-supply-chain` — Logistics & Quản lý chuỗi cung ứng | 4 | `it_manager` / `ot_engineer` |
| 7 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `finance-banking-accounting-hr` — Tài chính, Ngân hàng, Kế toán & Nhân sự | 5 | `data_analyst` / `it_manager` |
| 8 | `engineering-manufacturing-construction` — Kỹ thuật, Sản xuất & Xây dựng | `mechanical-automotive-automation` — Cơ khí, Ô tô & Tự động hóa | 4 | `ot_engineer` / `engineer` |
| 9 | `engineering-manufacturing-construction` — Kỹ thuật, Sản xuất & Xây dựng | `architecture-construction-environment` — Kiến trúc, Xây dựng & Môi trường | 4 | `engineer` / `it_manager` |
| 10 | `engineering-manufacturing-construction` — Kỹ thuật, Sản xuất & Xây dựng | `agriculture-forestry-fisheries-biotech` — Nông, Lâm, Thủy sản & Công nghệ sinh học | 3 | `engineer` |
| 11 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `healthcare-pharmacy-wellness` — Y tế, Dược & Chăm sóc sức khỏe | 6 | `engineer` |
| 12 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `education-training-languages` — Sư phạm, Giáo dục & Ngôn ngữ | 4 | `it_manager` |
| 13 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `hospitality-tourism-culinary` — Du lịch, Nhà hàng, Khách sạn & Ẩm thực | 4 | `it_manager` |
| 14 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `law-admin-psychology-social` — Luật, Hành chính, Tâm lý & Khoa học xã hội | 5 | `it_manager` |
| **Tổng** | **4 Nhóm ngành lớn** | **14 Ngành nghề** | **59 Chuyên ngành** | **100% tương thích 5 User Classes** |

---

## 3. Quy tắc Xác thực & Sử dụng trong Hệ thống
1. **Ràng buộc phân cấp (Hierarchical Integrity):**
   - Nếu chọn `specialization_code` (Cấp 3) thì bắt buộc phải có `industry_sector_code` (Cấp 2) và `industry_group_code` (Cấp 1) tương ứng đúng nhánh.
   - Nếu chọn `industry_sector_code` (Cấp 2) thì bắt buộc `industry_group_code` (Cấp 1) phải là cha hợp lệ. Sai phân cấp trả về HTTP `422 VALIDATION_ERROR`.
2. **Nguồn dữ liệu chuẩn (Single Source of Truth):**
   - Backend định nghĩa tại `backend/app/modules/profile/taxonomy.py` và cung cấp qua `GET /api/v1/users/career-taxonomy`.
   - Frontend đồng bộ kiểu chặt tại `frontend/src/features/profile/taxonomy.ts` và render qua `CareerTaxonomySelector.tsx` xuyên suốt `/register`, `/verify-email`, `/profile` (Bước 1 — bắt buộc Cấp 1 trong Guided Mode), đồng thời cấp danh sách chip gợi ý kỹ năng nhanh **0 lượt AI** theo 4 Nhóm ngành lớn tại Bước 4 (`SkillsTab.tsx`), hiển thị breadcrumb trên `/dashboard`, `/resume`, `/career`, `/portfolio`, `/p/[slug]` và Landing Page (`/`).
3. **Làm giàu AI Gateway Context:**
   - Đường dẫn phân cấp `career_taxonomy_path` (VD: `Công nghệ & Dữ liệu / Công nghệ thông tin (IT) & Phần mềm / Quản trị hệ thống`) được tự động nạp vào block `CONTEXT` của toàn bộ tác vụ AI đa ngành (**AI Resume Analyzer, ATS CV Generator, CV-vs-JD Match, Cover Letter, AI Career Coach, AI Portfolio Generator, AI Interview Coach, Salary Intelligence & Learning Engine**).
