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


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/TAX: Quản trị taxonomy không phá dữ liệu *(Đã triển khai thực tế — P9.10 | Migration `018_taxonomy_master_data`)*
Giữ nguyên 4 nhóm ngành, 14 ngành và 59 chuyên ngành (**77 node gốc** được seed tự động idempotent qua `bootstrap_admin.py`), giữ nguyên `industry_group_code`, `industry_sector_code`, `specialization_code` đang lưu.
- **Lưu trữ Master Data (`018_taxonomy_master_data` — 51 bảng):**
  - `taxonomy_nodes(id, code UNIQUE, level 1|2|3, parent_code FK, name_vi, name_en, description_vi, description_en, legacy_user_class, sort_order, is_active, version, effective_at, deleted_at, created_at, updated_at)`.
  - `taxonomy_aliases(id, old_code UNIQUE, canonical_code FK, alias_vi, alias_en, reason, effective_at, created_by, created_at)`.
- **API CRUD & Public:**
  - Public: `GET /api/v1/users/career-taxonomy` đọc cây đang `is_active = true` từ PostgreSQL (kèm mô tả & alias tìm kiếm; fallback an toàn về hằng số 4/14/59).
  - Admin (`/api/v1/admin/taxonomy/*` — RBAC `master_data:read` / `master_data:write`): `GET ""` (kèm `profile_usage_count`), `POST /nodes`, `PATCH /nodes/{id}` (tăng `version`, khóa bất biến `code`), `DELETE /nodes/{id}` (chặn `409 TAXONOMY_HAS_CHILDREN` hoặc `409 TAXONOMY_IN_USE`, chỉ soft-delete khi chưa có hồ sơ tham chiếu), `POST /aliases`, `DELETE /aliases/{id}`. Mọi thay đổi đều ghi `admin_audit_events`.
- **UI/UX đồng bộ:**
  - Control Panel `/admin/taxonomy` (`AdminTaxonomyView.tsx`): bố cục Master-Detail 2 cột, cây 3 cấp mở/đóng, lọc trạng thái, huy hiệu số hồ sơ đang dùng, CRUD VI/EN + Alias.
  - Ứng dụng (`useCareerTaxonomyQuery()` + `CareerTaxonomySelector.tsx`): tải động từ API Master Data, tích hợp **ô tìm nhanh 1 chạm (VI / EN / Alias)** tự điền đủ L1 → L2 → L3, hiển thị mô tả chuyên ngành và giữ nhãn *(Mã lưu trữ)* nếu mã cũ bị ẩn.
### Kiểm chứng thực tế (`P9.10`)
`alembic current -> 018_taxonomy_master_data (head)` (51 bảng), `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`116/116 passed`, gồm `test_taxonomy_master_data.py`), `npx tsc --noEmit` + `npm run lint` (0 lỗi), `npm run build` (`28/28` routes).


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---

## Cập nhật Đồng bộ sau Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

- **Trạng thái Database & Migration:** `018_taxonomy_master_data` tiếp tục là **Alembic head duy nhất** toàn hệ thống (không phát sinh schema drift trong suốt Phase 10), giữ nguyên 77 node chuẩn (`4 L1 / 14 L2 / 59 L3`) và bảng alias đa ngôn ngữ.
- **Độ ổn định CI & Fallback:** Endpoint `GET /api/v1/users/career-taxonomy` đã được xác nhận fallback an toàn về cây taxonomy tĩnh 4/14/59 khi DB tạm gián đoạn hoặc trong môi trường CI không nối DB live.
- **Chuẩn bị tích hợp Đa tổ chức tương lai (Group G):** Trong đặc tả `docs/phase10/P10_ORG_FOUNDATION.md`, bảng `organizations` đã thiết kế trường `industry_code` tham chiếu logic trực tiếp tới `career_taxonomy_nodes.code` để đồng bộ hóa phân loại ngành nghề từ cấp cá nhân lên cấp doanh nghiệp ở giai đoạn sau Gate 3/4.
