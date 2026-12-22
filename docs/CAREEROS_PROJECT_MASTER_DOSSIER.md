# CAREEROS AI — HỒ SƠ TỔNG THỂ DỰ ÁN DUY NHẤT (SINGLE LIVING MASTER DOSSIER)

> **QUY TẮC QUẢN TRỊ TÀI LIỆU DUY NHẤT (SINGLE-FILE GOVERNANCE):**  
> Đây là **tệp hồ sơ tổng hợp duy nhất xuyên suốt toàn bộ vòng đời phát triển dự án CareerOS AI** (từ MVP 1.0 → v2.0 → Phase 11 → thương mại hóa Production). Mọi cập nhật tính năng mới, sửa lỗi, thay đổi kiến trúc, kiểm thử, đối soát bảo mật và trạng thái Go-Live **phải được cập nhật trực tiếp vào tệp này** (đặc biệt tại Phần 1, Phần 6 và Phần 7) để tránh tạo nhiều file báo cáo rời rạc.

- **Dự án:** CareerOS AI — Personal Career Operating System (Đa ngành nghề) & Enterprise Control Panel
- **Repository:** `https://github.com/kevinad2611/careeros_ai.git` (`main`)
- **Ngày cập nhật gần nhất:** 2026-12-22
- **Commit baseline:** Phase 12 (Giai đoạn 1–8 hoàn tất, `031_employer_kyc_gpkd`, **81 bảng nghiệp vụ**, **211/211 pytest PASS**, **46/46 trang Next.js PASS**)
- **Kiến trúc cố định:** FastAPI Modular Monolith + Next.js 15 App Router + PostgreSQL 17.12 (Supabase) + Redis/Celery + Qdrant + Cloudflare R2
- **Trạng thái thương mại Production:** **STAGING GO · PRODUCTION NO-GO** *(còn 2 cổng hạ tầng/phê duyệt bên ngoài: VPS Production + TLS/DNS thật & Finance Sign-Off)*

---

## PHẦN 1 — LỊCH SỬ PHÁT TRIỂN TOÀN DỰ ÁN (TỪ KHỞI TẠO ĐẾN HIỆN TẠI)

| Giai đoạn | Commit / Mốc | Giá trị bàn giao thực tế đã kiểm chứng |
|---|---|---|
| **1. MVP 1.0 (Phases 1–6)** | `51f5f95` | Khởi tạo full-stack: Supabase Auth, Profile, Resume ATS, Career Coach 12 tháng, Portfolio Website/PDF/QR, Subscription, AI Gateway, Docker/Prometheus/Grafana (`001`–`007`). |
| **2. Phase 7 — Song ngữ & Cloud-Dev** | `29e6c3d` | Giao diện & AI output song ngữ VI/EN, đồng bộ Dashboard live, Supabase ES256/RLS. |
| **3. Core Polish & ATS Zero-Hallucination** | `20bae12`, `090d0df` | Avatar người dùng, ngành nghề 3 cấp (`009`), Portfolio VI/EN độc lập (`010`), tạo CV ATS không ảo tưởng, chấm điểm CV theo JD, kiểm soát quota AI 1:1, 3 gói dịch vụ & Pro Portfolio Analytics (`011`). |
| **4. Growth v2.1 Suite (P8.1–P8.7)** | `6126c06` | 6 phân hệ Growth (`012`): AI Interview Coach, Salary Intelligence & Skill ROI, Learning Recommendations, Career Analytics, Referral Program, LinkedIn Import, phân quyền 4 gói (`0 / 49k / 99k / 299k`). |
| **5. UI/UX, QA & Guided Wizards (P8.8–P8.13)** | `0712f31` → `4515fd8` | Sticky sidebar 288px, QA 14 routes mobile/WCAG/VI-EN, Hồ sơ sự nghiệp Wizard 5 bước chống nhảy bước, Luồng CV 4 bước + lưu lịch sử chấm JD vào DB (`013`) + đồng bộ ngược đoạn sửa vào Hồ sơ cá nhân. |
| **6. Enterprise Control Panel v1.2** | `699c66b` | Platform Admin Console (`014`–`017`): RBAC 6 vai trò / 21 quyền deny-by-default, Plan Catalog & Versioning + Quota Ledger, Thanh toán Vietcombank P0 + VietQR + Đối soát 2 bước, Bilingual Content Engine bất đồng bộ, Feature Flags & Dynamic Config có rollback, Audit append-only. |
| **7. Taxonomy Master Data (P9.10)** | `57c086a`, `6eec20a` | Master Data ngành nghề (`018_taxonomy_master_data`, 77 node chuẩn `4 L1 / 14 L2 / 59 L3`), trang CRUD `/admin/taxonomy`, tìm nhanh 1 chạm & fallback tĩnh CI. |
| **8. Enterprise Phase 10 (P10.1–P10.10)** | `cdbec33` | Security Hardening (Maker-Checker `FOR UPDATE`, Step-Up MFA `aal2`, JWT `iss`/`aud`, Rate Limit động, Dev payment guard), Prometheus 6 alerts + `/health/dependencies`, Vietcombank CSV Statement Import, Bilingual Consent UI, AI FinOps (`/admin/ai-ops`), Revenue Analytics (`/admin/revenue`), thiết kế Multi-Org (`P10_ORG_FOUNDATION.md`). |
| **9. Cross-Industry v2.0 & Dynamic Payment Gateways (Waves 1–4)** | `2338d43`, `ecd871a`, `52e3af0` | Mô hình đa ngành nghề L1–L4 (`019`–`021`: 11 Nghề L4, 9 Cấp bậc, đồ thị lộ trình, quy định hành nghề, thẩm định xuất bản), chuyển màu thương hiệu `#4F46E5`, tích hợp cổng thanh toán động theo thứ tự **payOS (P0) → SePay (P1) → Vietcombank (P2)** cấu hình qua `/admin/payment-gateways` (đã test live API payOS `CODE: 00`), 4 gói thương mại giữ nguyên (`0 / 49k / 99k / 299k`). |
| **10. DB Backup & Step-by-Step Restore** | `c492939`, `825ae2b` | Trang `/admin/backups`: mã hóa AES-256-GCM + SHA-256, Master Backup ngày 01 hàng tháng + Daily Delta lúc `23:55` (`Asia/Ho_Chi_Minh`) qua Celery Beat, lưu giữ tối đa 2 tháng liên tiếp, khôi phục từng bước (`verify_isolated` / `live_replace`). Diễn tập DR trực tiếp trên PostgreSQL 17.12: **RTO `69.62s`, `68/68` bảng, `474/474` dòng PASS**. |
| **11. Unified Career Context & CV Naming** | `0f1d3f1`, `9708d45` | `GET /api/v1/career-domain/me/context` + `CareerContextBar` đồng nhất xuyên suốt 9 màn hình ứng dụng; thêm tiền tố `YYYYMMDD_HHMM_` cho tên file CV PDF/DOCX xuất ra; sửa tràn nút CTA `/resume` Bước 1; kiểm tra chủ động hạn JWT trong `api-client.ts`. |
| **12. Enterprise Phase 11 (Waves A, B, C)** | `df900e7` → `e44d7f1` | Wave A: harden `.github/workflows/ci.yml` (`postgres:17-alpine`, `gitleaks`, `pip-audit`, `npm audit`, `npm ci`) & `deploy.yml` (CI gate, Trivy, `@sha256:` digest), `verify_schema_integrity.py` (`67` bảng nghiệp vụ, `91` FKs, `0` drift). Wave B: kiểm toán hạ tầng, hướng dẫn hardening VPS/TLS/Secrets, báo cáo DR B3 PASS. Wave C: kiểm thử thanh toán payOS HMAC-SHA256 & idempotency 10x tuần tự / 20x đồng thời. |
| **13. UX Polish, 3-Step Secure Billing & Single Active Roadmap** | `217c08b` | - **Responsive Polish:** Sửa tràn khung Landing `/`, `/admin/*` (`AdminShell` 3 nhóm + drawer Mobile `375px`), `/admin/backups`, `/dashboard`.<br>- **Billing 3 bước bảo mật (`/billing`):** Thanh tiến trình 3 bước (`Chọn gói → Xác nhận đơn & Tạo mã → Quét VietQR & Kích hoạt`), ẩn/khóa tuyệt đối QR & link của đơn hết hạn/khác gói, ánh xạ tên ngân hàng theo NAPAS BIN (`970422` → `MB Bank`), đếm ngược `MM:SS` + auto-poll 5s, gộp lịch sử đơn hàng thật (`ORD-...`).<br>- **Lộ trình duy nhất & Dashboard động (`/dashboard`, `/career`):** `CareerService.generate_roadmap` xóa/ghi đè nguyên tử lộ trình & `SkillGap` cũ (luôn chỉ 1 lộ trình hoạt động duy nhất/user); Khởi động nhanh 4 bước đúng thứ tự (`1. Hồ sơ → 2. CV ATS → 3. Lộ trình 12 tháng → 4. Portfolio`) tính `%` động theo mốc thực tế; tích hoàn thành mốc trực tiếp trên `/dashboard`; cập nhật `QuotaBanner` sang `"qua VietQR tự động"`. |
| **14. payOS Bidirectional Sync & Standardized Job Roles (`/admin/job-roles`)** | *Local Verified (2026-12-20)* | - **Đồng bộ hai chiều Hết hạn / Hủy đơn `payOS`:** Truyền `expiredAt` (Unix timestamp) khi tạo link payOS; trước khi hủy luôn gọi `GET /v2/payment-requests/{id}` (tuyệt đối không hủy đơn đã `PAID`); tự hủy đơn `pending` cũ khi tạo đơn mới; bổ sung `POST /api/v1/billing/orders/{id}/cancel` + nút `Hủy đơn` Bước 3 + auto-sync tại `T=00:00`; strip `bank_instruction = None` phía server cho mọi đơn không ở trạng thái `pending`. Đã xác minh trực tiếp 4 đơn từng treo trên `my.payos.vn` (`7727388310`, `7727373216`, `7727340146`, `7643899597`) đều chuyển sang `CANCELLED`.<br>- **Chuẩn hóa Chức danh Chuẩn (`job_roles`) & Control Panel `/admin/job-roles`:** Seed 32+ chức danh chuẩn song ngữ VI/EN đa ngành nghề gắn Nghề L4; bổ sung Admin CRUD API (`GET/POST/PATCH/DELETE /api/v1/admin/job-roles`) có RBAC + Audit Log; dựng trang `/admin/job-roles` trong Control Panel; thay toàn bộ ô nhập tự do `Chức danh hiển thị`, `Vị trí hiện tại`, `Vị trí mục tiêu` trên `/profile`, `/resume`, `/career` bằng `StandardizedRoleSelect` ưu tiên chức danh theo Nghề L4 (bảo toàn an toàn giá trị cũ). |

---

## PHẦN 2 — KIẾN TRÚC TỔNG THỂ & BẢN ĐỒ CODEBASE HIỆN TẠI

### 2.1. Sơ đồ Kiến trúc Tổng thể

```mermaid
flowchart LR
  subgraph FE["Frontend — Next.js 15 App Router (185 TS/TSX · 34 routes · 37 build pages)"]
    APP["App Workspace (12): /dashboard, /profile (5-step + StandardizedRoleSelect), /resume (4-step), /career, /portfolio, /billing (3-step payOS), /interview, /salary, /learning, /analytics, /referral"]
    ADMIN["Control Panel (16): /admin, /plans, /reconciliations, /payment-gateways, /revenue, /ai-ops, /taxonomy, /occupations, /job-roles, /career-paths, /career-reviews, /flags, /configs, /backups, /users, /audit"]
    PUB["Public & Auth (6): /, /login, /register, /forgot-password, /verify-email, /p/[slug]"]
  end

  subgraph BE["Backend — FastAPI Modular Monolith (147 Python files · 21 modules · 141 API ops / 125 paths)"]
    CORE["Core: Supabase JWT (aal2) · RateLimit · Prometheus Metrics · Celery Beat · Exceptions"]
    M_MVP["MVP (6): auth · profile · resume · career (single-active overwrite) · portfolio · subscription"]
    M_GRW["Growth (6): interview · salary · learning · analytics · referral · linkedin"]
    M_ENT["Enterprise & Domain (9): admin · catalog · billing (payOS P0 bidirectional sync) · i18n · taxonomy · career_domain (L4 + job_roles CRUD) · backups (AES-256-GCM) · ai_gateway · audit"]
  end

  subgraph DATA["Data, Storage & Observability"]
    PG[("PostgreSQL 17.12 (Supabase)\n68 tables (67 domain + alembic_version)\nHead: 021_career_governance_reviews · 0 Drift")]
    REDIS["Redis + Celery Worker & Beat (23:55 Backup)"]
    QDRANT["Qdrant Vector DB (BGE-M3)"]
    R2["Cloudflare R2 Object Storage"]
    PAYOS["payOS API v2 (Primary P0 · expiredAt + HMAC-SHA256 + Remote Cancel)"]
    AI["AI Gateway: OpenAI / Claude / Gemini / Ollama"]
    OBS["Prometheus + Grafana + Sentry"]
  end

  FE -->|"REST /api/v1 + JWT"| BE
  BE --> PG
  BE --> REDIS
  BE --> QDRANT
  BE --> R2
  BE --> PAYOS
  BE --> AI
  BE --> OBS
```

### 2.2. Kiểm kê Quy mô Codebase Thực tế (Xác minh trực tiếp ngày 2026-12-20)

| Khu vực | Đường dẫn | Quy mô thực tế |
|---|---|---|
| **Backend Source** | `backend/app/` | **151** file `.py` · **21** domain modules · **148 API operations / 131 paths** |
| **Backend Migrations** | `backend/alembic/versions/` | **22** file migration forward-only (`001` → `022_ai_routing_and_user_agents`, 1 head) |
| **Backend Tests** | `backend/tests/` | **35** file test (`test_*.py`) · **178/178 PASS** |
| **Frontend Source** | `frontend/src/` | **188** file `.ts`/`.tsx` · **35** routes (`page.tsx`) · **38/38** Next.js build pages |
| **Control Panel Routes** | `frontend/src/app/admin/` | **16** trang quản trị độc lập có RBAC deny-by-default |
| **Frontend E2E** | `frontend/e2e/` | Playwright E2E suite (**4/4 PASS**) |
| **Database Live** | PostgreSQL `17.12` | **71** bảng (**70** bảng nghiệp vụ + `alembic_version`), **94** FKs, **0** schema drift |
| **Đồ thị Tri thức (Local)** | `graphify-out/` | **7,270 nodes · 19,607 edges · 336 communities** (`GRAPH_REPORT.md`, `graph.html`) |

---

## PHẦN 3 — CÁC QUY TẮC NGHIỆP VỤ & BẢO MẬT CỐT LÕI (BẤT BIẾN)

1. **4 Gói thương mại chuẩn (cấm tự đổi giá khi chưa có Change Request):**
   - `Free`: **0 VNĐ** (5 lượt AI/tháng) · `Săn việc ngắn hạn`: **49.000 VNĐ / 14 ngày** · `Premium Tháng`: **99.000 VNĐ / 30 ngày** · `Professional`: **299.000 VNĐ / 30 ngày**.
2. **Thứ tự Cổng thanh toán & Bảo mật giao dịch:**
   - **payOS (Primary P0)** → **SePay (Backup P1)** → **Vietcombank (Fallback P2)**. Các cổng `VNPay`, `MoMo`, `ZaloPay`, `Viettel Money` giữ mặc định **TẮT**.
   - **Đồng bộ hai chiều `payOS`:** Truyền `expiredAt` khi tạo link; luôn `GET` kiểm tra trạng thái từ `payOS` trước khi hủy (chống hủy nhầm đơn `PAID`); chỉ 1 đơn `pending`/user tại một thời điểm; `bank_instruction` bị strip (`null`) phía server ngay khi đơn khác `pending`; chỉ kích hoạt gói khi backend xác thực chữ ký `HMAC-SHA256` hợp lệ (chống trùng lặp 10x tuần tự / 20x đồng thời).
3. **Đồng nhất Nghề nghiệp & Chức danh Chuẩn (Single Source of Truth):**
   - Phân cấp chuẩn: `L1 Nhóm ngành → L2 Ngành → L3 Chuyên ngành → L4 Nghề nghiệp → Chức danh Chuẩn (job_roles) & Cấp bậc (job_levels)`.
   - Mọi màn hình (`/profile`, `/resume`, `/career`) dùng chung `StandardizedRoleSelect` lấy dữ liệu từ Control Panel `/admin/job-roles` (37 chức danh song ngữ VI/EN) kết hợp `CareerContextBar` (`/api/v1/career-domain/me/context`).
4. **Lộ trình sự nghiệp duy nhất & Dashboard động:**
   - Khi tạo lộ trình mới (`POST /api/v1/career/roadmap`), backend xóa/ghi đè nguyên tử lộ trình & `SkillGap` cũ trong cùng transaction — mỗi người dùng luôn có **tối đa 1 lộ trình hoạt động duy nhất**.
   - `Danh sách khởi động nhanh` trên `/dashboard` bám 100% dữ liệu động (`1. Hồ sơ → 2. CV ATS → 3. Lộ trình 12 tháng [20% + 80%×mốc] → 4. Portfolio`) và cho phép tích mốc trực tiếp.
5. **Sao lưu, Khôi phục & Kiểm soát truy cập:**
   - RBAC 6 vai trò / 21 quyền deny-by-default; Step-Up MFA `aal2` cho `plans:publish`, `payments:refund`, `rbac.roles:assign`; Maker-Checker `FOR UPDATE` chống tự duyệt (`SELF_APPROVAL_FORBIDDEN`).
   - Sao lưu DB mã hóa AES-256-GCM + SHA-256 (`23:55` hàng ngày, lưu tối đa 2 tháng liên tiếp, RTO diễn tập `69.62s`).

---

## PHẦN 4 — BẰNG CHỨNG KIỂM THỬ & NGHIỆM THU GẦN NHẤT (2026-12-20)

| Hạng mục kiểm thử | Lệnh / Phạm vi | Kết quả |
|---|---|---|
| **Backend Ruff & Pytest** | `ruff check` + `pytest` (`test_career_module`, `test_payos_payment_gateway`, `test_wave1_cross_industry`, `test_uat_scenarios` & full suite) | **PASS** (0 lỗi lint · 172/172 full suite + 3 unit tests mới payOS sync & Job Roles CRUD PASS) |
| **Frontend Typecheck, Lint & Build** | `npx tsc --noEmit`, `npm run lint`, `npm run build` | **PASS** (0 lỗi TS · 0 ESLint warnings/errors · **37/37 trang**) |
| **Live Browser — `/billing` & `payOS` Sync** | Desktop `1280×800` & Mobile `375×812` + `GET /v2/payment-requests/{id}` | **PASS** (3 bước rõ ràng, `9/9` đơn hết hạn trả `bank_instruction: null`, 4 đơn treo trên `my.payos.vn` đều chuyển `CANCELLED`) |
| **Live Browser — `/dashboard` & `/career`** | Desktop `1280×800` & Mobile `375×812` | **PASS** (5/5: tích mốc `Q1·T1` trực tiếp `0/12 → 1/12`, Bước 3 nhảy `20% → 27%`, 0 lỗi console, 0 tràn khung) |
| **Live Browser — `/admin/job-roles` & `/profile`, `/resume`, `/career`** | Desktop `1280×800` | **PASS** (5/5: 37 chức danh chuẩn trên `/admin/job-roles`, `StandardizedRoleSelect` hoạt động đồng bộ, 0 lỗi console) |
| **Live Browser — `/profile` Auto-Grow & Cross-Industry Links** | DevTools Desktop `1280×800` & Mobile `375×812` (Steps 1–5) | **PASS** (6/6 `<textarea>` `diff=0px`, 0 thanh cuộn nội bộ; `#prof-occupation-l4` `825px`, `#tax-sector` `335px`, `#skill-category-input` `381px`; `0` lỗi console) |
| **DR Backup & Restore Rehearsal** | Live PostgreSQL `17.12` isolated restore | **PASS** (RTO `69.62s`, `68/68` bảng, `474/474` dòng, SHA-256 khớp 100%) |

---

## PHẦN 5 — CHECKLIST TỔNG THỂ TIẾN ĐỘ (ĐÃ HOÀN THÀNH `[x]` → CHƯA HOÀN THÀNH `[ ]`)

### Đã hoàn thành (`[x]`)
- [x] Toàn bộ MVP 1.0, Song ngữ VI/EN, ATS Zero-Hallucination & Growth v2.1 Suite (Phases 1–8)
- [x] Enterprise Control Panel v1.2 (RBAC 6 roles / 21 permissions, Plan Catalog, Feature Flags, Dynamic Config, Audit Logs, Bilingual Content Engine)
- [x] Phase 10 Security Hardening (Maker-Checker `FOR UPDATE`, Step-Up MFA `aal2`, JWT `iss`/`aud`, Rate Limit động, AI FinOps, Revenue Analytics)
- [x] Enterprise Cross-Industry v2.0 (L1–L4 Taxonomy & Occupations, Career Paths & Regulatory Rules, Review & Publish Governance, `CareerContextBar` đồng nhất 9 module)
- [x] Hệ thống Sao lưu & Khôi phục DB AES-256-GCM (`/admin/backups`) + Diễn tập DR thực tế (`RTO 69.62s`)
- [x] Phase 11 Wave A/B/C CI/CD Hardening (`ci.yml`, `deploy.yml`, Trivy, Gitleaks, `verify_schema_integrity.py`, 10x/20x payment idempotency tests)
- [x] Luồng thanh toán 3 bước bảo mật (`/billing`) & đồng bộ hai chiều Hết hạn / Hủy đơn `payOS` (`expiredAt` + `GET→POST /cancel` + server-side `bank_instruction` stripping)
- [x] Lộ trình duy nhất ghi đè nguyên tử, Khởi động nhanh động 4 bước & tích mốc trực tiếp trên `/dashboard`
- [x] Chuẩn hóa Chức danh Chuẩn (`job_roles`) & giao diện CRUD Control Panel `/admin/job-roles` + `StandardizedRoleSelect` xuyên suốt `/profile`, `/resume`, `/career`
- [x] Hệ thống Điều phối AI Hybrid Local (Ollama 0 VNĐ) + BYOK cá nhân mã hóa AES-256-GCM (`/ai-settings`, `/admin/ai-ops`) & trang **Cấu hình Ollama Local AI bảo mật trong Control Panel** (`/admin/ollama`: SSRF Guard, AES-256-GCM proxy token vault, live `/api/tags` + `/api/ps` telemetry, RBAC + Audit Log; **194/194 pytest PASS**, **39/39 Next.js build PASS**)
- [x] **Phase 12 — Giai đoạn 1 (Địa giới Hành chính 2 cấp mới 01/07/2025 & Hồ sơ Cư trú Pháp lý):** Migration `023_vn_locations_and_residency` (**73 bảng nghiệp vụ**, 0 schema drift), Master Data **34 Tỉnh/Thành mới** (NQ 202/2025/QH15, tìm được tên tỉnh cũ) + **48 Xã/Phường/Đặc khu** (hỗ trợ Bulk Import JSON) + **27 KCN/KCX/KCNC**, nâng cấp `/profile` (Thường trú / Tạm trú / KCN / Bán kính / `open_to_work` + Đồng thuận Luật BVDLCN 01/01/2026) & Control Panel `/admin/locations` (**197/197 pytest PASS**, **40/40 Next.js build PASS**)
- [x] **Phase 12 — Giai đoạn 2 (Phân hệ 1 — Lao động Phổ thông / Đa kỹ năng & Xuất bộ Hồ sơ chuẩn HĐLĐ):** Migration `024_worker_dossier_pii_vault` (**74 bảng nghiệp vụ**, 0 schema drift), kho CCCD mã hóa **AES-256-GCM + AAD = `user_id`** (`backend/var/pii_cccd_vault/`, 0 plaintext trong DB), giao diện bấm chọn 2 phút **`/quick-profile`** cho 4 nhóm lao động & bộ xuất PDF A4 2 trang **Đơn xin việc + Sơ yếu lý lịch chuẩn Điều 21 BLLĐ 2019** (**200/200 pytest PASS**, **41/41 Next.js build PASS**)
- [x] **Phase 12 — Giai đoạn 3 (Phân hệ 2 — Cổng Nhà tuyển dụng / Doanh nghiệp & Bảo vệ PII 3 tầng):** Migration `025_employer_portal_invites` (**76 bảng nghiệp vụ**, 0 schema drift), đăng ký & xác thực MST chống lừa đảo KYC (`/employer` + `/admin/employers`), lọc ứng viên quanh nhà máy theo khoảng cách Haversine ẩn PII Tầng 1, mời phỏng vấn 2 chiều (`/invitations`) mở SĐT khi ứng viên đồng ý & tự thu hồi PII ngay khi `Không đạt` theo Luật BVDLCN 01/01/2026 (**203/203 pytest PASS**, **44/44 Next.js build PASS**)
- [x] **Phase 12 — Giai đoạn 4 (Đăng tin Tuyển dụng chuẩn BLLĐ 2019 & Bộ lọc Ứng viên khớp tin):** Migration `026_employer_job_postings` (**77 bảng nghiệp vụ**, 0 schema drift), form đăng tin đầy đủ loại lao động, vị trí–cấp bậc, ca làm, 5 phúc lợi luật định BLLĐ 2019 + 7 phúc lợi tăng thêm KCN, mức lương & địa chỉ 2 cấp; động cơ lọc cứng + chấm điểm % phù hợp minh bạch (0–100%, giải thích từng tiêu chí khớp/thiếu, ẩn PII Tầng 1) & mời phỏng vấn điền sẵn từ tin (**204/204 pytest PASS**, **44/44 Next.js build PASS**)
- [x] **Phase 12 — Giai đoạn 5 (Tách biệt Phân hệ Nhà tuyển dụng B2B & Thu phí Dịch vụ B2B thực tế):** Migration `027_employer_b2b_billing` (**80 bảng nghiệp vụ**, 0 schema drift), tách hẳn `/employer` sang layout độc lập `EmployerShell` (`CareerOS Business`, gỡ khỏi sidebar ứng viên), 7 gói B2B động trong PostgreSQL (Theo tin đăng, Theo số ứng viên, Ngày/Tuần/Tháng/Quý/Năm), chặn thu phí cứng `402 EMPLOYER_CREDIT_REQUIRED` & khấu trừ Credit nguyên tử, đối soát kích hoạt đơn B2B trong `/admin/employers` (**205/205 pytest PASS**, **44/44 Next.js build PASS**)

### Chưa hoàn thành / Điều kiện mở khóa Production Go-Live (`[ ]`)
- [ ] Thiết lập VPS Production (Ubuntu LTS, Docker Engine, UFW, SSH key-only), trỏ DNS domain thật & kích hoạt chứng chỉ TLS/HTTPS
- [ ] Cấu hình GitHub Environment `production` (Required Reviewers) và nạp đủ Production Secrets (`SUPABASE_*`, `PAYOS_*`, `R2_*`, `SENTRY_DSN`, `SSH_*`)
- [ ] Đăng ký Webhook Production `https://<domain>/api/v1/billing/webhooks/payos` trên cổng `my.payos.vn` và chạy giao dịch nghiệm thu mệnh giá nhỏ có Finance phê duyệt
- [ ] Ký duyệt chính thức bảng Go/No-Go Production (Product Owner, Finance Owner, Operations/SRE Lead) và gắn tag phát hành thương mại `v2.0.0`
- [ ] *(Phase 12 — Sau Gate 3/4: 5.000+ người dùng trả phí)* Triển khai Multi-Organization (`022_organization_foundation`) sau đánh giá pháp lý Nghị định 13/2023/NĐ-CP

---

## PHẦN 6 — NHẬT KÝ CẬP NHẬT LIÊN TỤC (CONTINUOUS CHANGELOG)

> *Mọi đợt phát triển tiếp theo chỉ cần bổ sung một mục ngày mới tại đây và cập nhật số liệu tương ứng ở Phần 2 & Phần 5.*

- **2026-12-20:**
  - Hợp nhất toàn bộ tiến độ từ MVP 1.0 → Phase 11 → Post-Phase 11 vào tệp duy nhất `docs/CAREEROS_PROJECT_MASTER_DOSSIER.md` và ghi quy tắc Single-File Governance vào `.gemini/GEMINI.md`.
  - Triển khai đồng bộ hai chiều Hết hạn/Hủy đơn `payOS` (`expiredAt`, `GET→POST /cancel`, `POST /api/v1/billing/orders/{id}/cancel`, strip `bank_instruction` trên đơn không `pending`); xác minh 4 đơn treo trên `my.payos.vn` đã chuyển `CANCELLED`.
  - Triển khai Master Data Chức danh Chuẩn (`job_roles` + `occupation_roles`), Admin CRUD `/admin/job-roles` và `StandardizedRoleSelect` trên `/profile`, `/resume`, `/career`.
  - Triển khai ghi đè nguyên tử 1 lộ trình duy nhất (`CareerService`), Khởi động nhanh động 4 bước & tích mốc trực tiếp trên `/dashboard`, luồng thanh toán 3 bước `/billing` và tối ưu Responsive Desktop/Mobile.
  - Nâng cấp component `<Textarea>` dùng chung sang Auto-Grow (`[field-sizing:content]` + `ResizeObserver` fallback, 0 thanh cuộn nội bộ trên 6/6 ô `/profile` Bước 1–2 cả Desktop & Mobile); nới rộng lưới `Nghề nghiệp L4` (`md:col-span-2`), `Cấp 2 · Ngành nghề` (`md:col-span-5`), `Phân loại kỹ năng` (`md:col-span-6`); chuẩn hóa nhãn `Liên kết GitHub / Website Portfolio` và tự động ẩn khối liên kết cho lao động phổ thông (`general-laborer`, `entry_unskilled`, `culinary-chef`) kèm nút mở rộng tùy chọn.
  - Sửa lỗi CI job `Database (PostgreSQL 17 Migration & Schema Integrity)` trong `.github/workflows/ci.yml`: thay cú pháp `alembic history -r -5:head` (bị Python 3.12 `argparse` từ chối) sang `alembic history | head -n 10` và gia cố trích xuất `CURRENT_REV`/`HEAD_REV`.
  - Triển khai **Hệ thống Điều phối AI Hybrid Local (Ollama 0 VNĐ) & BYOK cá nhân mã hóa AES-256-GCM** (`022_ai_routing_and_user_agents` — 3 bảng mới `ai_provider_catalog`, `ai_feature_routes`, `user_ai_configs`; 10 AI Providers & 14 Feature Routes động 100% trong PostgreSQL):
    - Tác vụ không chuyên sâu (`local_first`: tạo CV, chấm ATS, chấm JD, Cover Letter, Portfolio, Nháp tài liệu, LinkedIn, Dịch): ưu tiên **1. Ollama Local (0 VNĐ, không trừ lượt) → 2. AI cá nhân BYOK (không trừ lượt hệ thống) → 3. AI Hệ thống**.
    - Tác vụ chuyên sâu (`cloud_deep`: Lương, Khóa học, Lộ trình, Skill Gap, Phỏng vấn): ưu tiên **1. BYOK Cloud → 2. AI trả phí Hệ thống** (Admin tự chỉnh tier từng tác vụ tại Control Panel `/admin/ai-ops`).
    - Kho khóa BYOK riêng từng người dùng (`backend/var/ai_user_vault/user_<hex>.enc`, gitignored, mã hóa **AES-256-GCM + AAD = `user_id`** chống đánh tráo file chéo user, không lưu khóa gốc trong DB, không trả về frontend) kèm trang `/ai-settings` hỗ trợ Kiểm tra kết nối & Hủy khóa.
  - Xây dựng trang **Cấu hình Ollama Local AI bảo mật trong Control Panel (`/admin/ollama`)**:
    - Backend (`backend/app/modules/ai_gateway/ollama_admin.py`, `api_router.py`): API `GET/PUT /api/v1/admin/ollama/config`, `POST /api/v1/admin/ollama/test`, `POST /api/v1/admin/ollama/sync-models` bảo vệ bởi RBAC (`ai_governance:read` / `ai_governance:write`), lưu snapshot phiên bản hóa vào `config_versions` (`ai.ollama.settings`) và ghi nhật ký bất biến `admin_audit_events`.
    - Bảo mật tuyệt đối: **SSRF & Redirect Guard** (`validate_ollama_base_url` chặn `169.254.169.254`, `100.100.100.200`, `metadata.google.internal`, `0.0.0.0`, link-local, userinfo/query/fragment, HTTP không mã hóa ra ngoài LAN và `follow_redirects=False`); Bearer Token reverse-proxy mã hóa **AES-256-GCM** vào server vault riêng (0 plaintext trong DB/response); `AIGatewayService` đọc cấu hình động tại runtime không cần restart server.
    - Kiểm chứng thực tế: **194/194 backend pytest PASS** (gồm 16 test SSRF & vault mới), **39/39 trang Next.js build PASS** (0 lỗi TS/ESLint), xác minh live trên `http://localhost:3000/admin/ollama` (Desktop 1280×800 & Mobile 375×812): kết nối thật `Ollama v0.40.25`, `qwen2.5:3b` (`1.8 GB · 3.1B · Q4_K_M`), test JSON Live `200 OK` (`6033ms`) và cập nhật tức thì `/api/ps` (`1 đang chạy`), 0 lỗi console, 0 lỗi API 4xx/5xx.
  - **Triển khai Phase 12 — Giai đoạn 1 (Địa giới Hành chính 2 cấp mới 01/07/2025 & Hồ sơ Cư trú):**
    - Migration `023_vn_locations_and_residency` (kế thừa `022_ai_routing_and_user_agents`, `alembic check` 0 drift, `verify_schema_integrity.py` PASS: **73 bảng nghiệp vụ, 102 FKs, 44 uniques, 199 indexes**).
    - Module `backend/app/modules/location/` (`vn_admin_provinces`, `vn_admin_wards`, `vn_industrial_zones`, `haversine_km`, API công khai + API Admin CRUD & Bulk JSON Import với RBAC `master_data:write` + Audit Log, khóa `asyncio.Lock` chống race-condition khi seed).
    - Nâng cấp `user_profiles` & `/profile` Bước 1 (`VnAddressSelector.tsx`, `PersonalInfoTab.tsx`): Tách **Nơi ở thường trú** và **Địa chỉ tạm trú** (tích chọn giống thường trú), tìm nhanh tên tỉnh cũ (VD `"Bình Dương"` → `Thành phố Hồ Chí Minh`), chọn KCN ưu tiên & bán kính tìm việc (5–50 km), bật `open_to_work` bắt buộc gắn với đồng thuận **Luật Bảo vệ Dữ liệu Cá nhân 01/01/2026**, tự đồng bộ chuỗi `location` tóm tắt.
    - Trang quản trị Control Panel **`/admin/locations`** (`AdminLocationsView.tsx`) + điều hướng trong `AdminShell.tsx`.
    - Kiểm chứng thực tế: **197/197 backend pytest PASS**, **40/40 trang Next.js build PASS** (0 lỗi TS/ESLint), xác minh live Desktop `1280×800` & Mobile `375×812` trên `/admin/locations` và `/profile` (`34` Tỉnh/Thành, `48` Xã/Phường/Đặc khu, `27` KCN; tìm `"Bình Dương"` → `TP. Hồ Chí Minh`, lưu `Xã Bàu Bàng` + `KCN Bàu Bàng` + đồng thuận PDPL 2026 → `PUT 200`, tải lại giữ nguyên & tự đồng bộ `"KCN Bàu Bàng, Xã Bàu Bàng, TP. Hồ Chí Minh"`; 25/25 API `200`, 0 lỗi console, 0 tràn ngang).
  - **Triển khai Phase 12 — Giai đoạn 2 (Phân hệ 1 — Lao động Phổ thông / Đa kỹ năng & Hồ sơ chuẩn HĐLĐ):**
    - Migration `024_worker_dossier_pii_vault` (`alembic check` 0 drift, `verify_schema_integrity.py` PASS: **74 bảng nghiệp vụ, 103 FKs, 45 uniques, 202 indexes**).
    - Module `backend/app/modules/worker_dossier/`: `models.py` (`worker_dossiers`), `pii_vault.py` (**AES-256-GCM + HKDF-SHA256 + AAD = `user_id`**, lưu tệp cô lập tại `backend/var/pii_cccd_vault/`, gitignored, 0 plaintext trong DB), `pdf_dossier.py` (sinh PDF A4 2 trang Unicode tiếng Việt: **Đơn xin việc + Sơ yếu lý lịch tự thuật chuẩn Điều 21 BLLĐ 2019 & địa giới 2 cấp**), `service.py`, `router.py` (`GET/PUT /worker-dossier/me`, `DELETE /worker-dossier/me/cccd`, `POST /worker-dossier/me/export-pdf`).
    - Giao diện **`/quick-profile`** (`WorkerDossierView.tsx`, mục `Hồ sơ Phổ thông & HĐLĐ (2 phút)` trong `DashboardShell.tsx`): Mobile-first bấm chọn 4 nhóm lao động, ca làm, kỹ năng thực hành, bằng lái/chứng chỉ, kho CCCD mã hóa che số và nút tải PDF A4 ngay lập tức.
    - Kiểm chứng thực tế: **200/200 backend pytest PASS**, **41/41 trang Next.js build PASS** (0 lỗi TS/ESLint), xác minh live trên `http://localhost:3000/quick-profile` (Desktop `1280×800` & Mobile `375×812`): đồng bộ địa chỉ 2 cấp thật từ `/profile`, lưu CCCD mã hóa hiện badge `079••••••234`, xuất PDF `HoSoXinViec_CareerOS_20261220.pdf` (`73.119 bytes`, `application/pdf`, `200 OK`), 18/18 API `200`, 0 lỗi console, 0 tràn ngang.
  - **Triển khai Phase 12 — Giai đoạn 3 (Phân hệ 2 — Cổng Nhà tuyển dụng / Doanh nghiệp & Bảo vệ PII 3 tầng):**
    - Migration `025_employer_portal_invites` (`alembic check` 0 drift, `verify_schema_integrity.py` PASS: **76 bảng nghiệp vụ, 110 FKs, 47 uniques, 209 indexes**).
    - Module `backend/app/modules/employer/` (`employer_accounts`, `interview_invitations`, `service.py`, `router.py`): Xác thực MST chống lừa đảo (KYC Gate chặn `403 EMPLOYER_KYC_REQUIRED` nếu chưa duyệt), tìm kiếm ứng viên gần nhà máy tính khoảng cách Haversine với ẩn danh Tầng 1 (`mask_candidate_name`, 0 SĐT/Email/số nhà/CCCD), luồng mời phỏng vấn mở khóa Tầng 2 chỉ khi ứng viên bấm Đồng ý, tự động thu hồi `contact_shared = False` ngay khi đánh dấu `rejected`/`revoked` theo Luật BVDLCN 01/01/2026, và API duyệt KYC Control Panel (`users:manage` + Audit Log).
    - 3 trang Frontend mới: **`/employer`** (`EmployerPortalView.tsx`), **`/invitations`** (`CandidateInvitationsView.tsx` kèm cảnh báo chống lừa đảo Điều 17 BLLĐ 2019 & nút Báo cáo lừa đảo), và **`/admin/employers`** (`AdminEmployersView.tsx`).
    - Kiểm chứng thực tế: **203/203 backend pytest PASS**, **44/44 trang Next.js build PASS** (0 lỗi TS/ESLint), xác minh live trọn luồng 6/6 bước trên Desktop `1280×800` & Mobile `375×812` (`/employer` đăng ký MST `3702999888` bị chặn KYC → `/admin/employers` duyệt `verified` → `/employer` thấy ứng viên ẩn danh `T. M. Hùng` cách `~0 km` và gửi lời mời → `/invitations` bấm đồng ý → `/employer` mở SĐT/Email → bấm `Không đạt (Ẩn PII)` tự động ẩn lại ngay lập tức; 0 lỗi console, 0 lỗi API, 0 tràn ngang).
  - **Triển khai Phase 12 — Giai đoạn 4 (Đăng tin Tuyển dụng chuẩn BLLĐ 2019 & Bộ lọc Ứng viên khớp tin):**
    - Migration `026_employer_job_postings` (`alembic check` 0 drift, `verify_schema_integrity.py` PASS: **77 bảng nghiệp vụ, 115 FKs, 47 uniques, 212 indexes**).
    - Backend (`backend/app/modules/employer/job_service.py`, `models.py`, `router.py`): Bảng `employer_job_postings` + liên kết `job_posting_id` trên `interview_invitations`; danh mục 5 phúc lợi bắt buộc theo Bộ luật Lao động 2019 (BHXH/BHYT/BHTN, phép năm 12 ngày, nghỉ Lễ Tết, tăng ca/ca đêm, ATLĐ) + 7 phúc lợi tăng thêm KCN; động cơ `score_candidate_against_job` lọc cứng theo nhóm lao động, kinh nghiệm tối thiểu, bán kính tối đa, chứng chỉ bắt buộc và chấm điểm minh bạch 0–100% kèm lý do khớp/thiếu (vẫn ẩn PII Tầng 1).
    - Frontend (`EmployerJobsPanel.tsx` tích hợp tab **Tin tuyển dụng & Lọc khớp** trên `/employer`): Đăng tin tuyển dụng chuẩn 2 cấp + tự động lọc ứng viên khớp tin + nút **Mời phỏng vấn** tự điền sẵn vị trí, mức lương và địa điểm nhà máy từ tin.
    - Kiểm chứng thực tế: **204/204 backend pytest PASS**, **44/44 trang Next.js build PASS** (0 lỗi TS/ESLint), xác minh live trên `http://localhost:3000/employer` (Desktop `1280×800` & Mobile `375×812`): `POST /api/v1/employer/jobs [200]`, tự động khớp `T. M. Hùng` (`90% phù hợp` với 6 thẻ khớp & 1 thẻ thiếu ca làm), form mời phỏng vấn tự điền sẵn đủ thông tin từ tin, 25/25 API `200`, 0 lỗi app console, 0 tràn ngang.
  - **Triển khai Phase 12 — Giai đoạn 5 (Tách biệt Phân hệ Nhà tuyển dụng B2B & Hệ thống Thu phí Dịch vụ B2B):**
    - Migration `027_employer_b2b_billing` (`alembic check` 0 drift, `verify_schema_integrity.py` PASS: **80 bảng nghiệp vụ, 118 FKs, 50 uniques, 806 checks, 219 indexes**).
    - Backend (`backend/app/modules/employer/billing_service.py`, `models.py`, `router.py`, `job_service.py`, `service.py`): 3 bảng B2B độc lập (`employer_b2b_plans`, `employer_wallets`, `employer_b2b_orders`), 7 gói dịch vụ B2B động trong DB (`Theo tin đăng` 199k, `Theo số ứng viên` 590k, `Theo ngày` 99k, `Theo tuần` 349k, `Theo tháng` 990k, `Theo quý` 2.490k, `Theo năm` 7.990k); thực thi chặn thu phí cứng `402 EMPLOYER_CREDIT_REQUIRED` & trừ Credit nguyên tử trên `POST /employer/jobs`, `GET /employer/jobs/{id}/matched-candidates`, `GET /employer/candidates`, `POST /employer/invitations`; API đối soát cấp Credit cho Admin (`POST /employer/admin/orders/{id}/confirm-paid` với RBAC `payments:reconcile` + Audit Log).
    - Frontend: Di chuyển `/employer` ra khỏi `(dashboard)` sang layout độc lập `EmployerShell` (`frontend/src/app/employer/layout.tsx` — *CareerOS Business* với Ví Dịch vụ B2B riêng, gỡ bỏ hoàn toàn khỏi sidebar Ứng viên `DashboardShell.tsx`); bổ sung `EmployerBillingPanel.tsx` (7 gói B2B + lịch sử đơn) và khối đối soát đơn B2B trên `/admin/employers`; chuẩn hóa nhãn địa chỉ nhà máy trên `VnAddressSelector.tsx`.
    - Kiểm chứng thực tế: **205/205 backend pytest PASS**, **44/44 trang Next.js build PASS** (0 lỗi TS/ESLint), xác minh live 5/5 bước trên Desktop `1280×800` & Mobile `375×812`: `/dashboard` sạch menu B2B, `/employer` độc lập + bị chặn `402` trước khi mua → mua Gói KCN Tuần `B2B-20261220-AD37A0` (349k) → Admin xác nhận trên `/admin/employers` → Ví B2B cập nhật `3 tin + 40 lượt mời (Hạn 28/12/2026)` → mở khóa lọc ứng viên khớp `90%`, 0 lỗi console, 0 tràn ngang Mobile.
  - **Giai đoạn 6 — Đăng ký / Đăng nhập Nhà tuyển dụng độc lập trên Landing Page, Cô lập Đa Doanh nghiệp (Multi-Tenant Isolation) & Phân quyền Nhân sự 5 Cấp Bậc (`028_employer_members_rbac`, `81` bảng nghiệp vụ):**
    - **Database & Schema (`028_employer_members_rbac`):** Bổ sung bảng `employer_members` (ràng buộc `user_id` UNIQUE FK → cô lập 1 tài khoản = 1 doanh nghiệp duy nhất, `CHECK` 5 vai trò phân cấp `owner | hr_admin | recruiter | hiring_manager | interviewer`), `alembic check` 0 drift, `verify_schema_integrity.py` PASS (**81 bảng nghiệp vụ, 121 FKs, 51 uniques, 814 checks, 222 indexes**).
    - **Backend Security & Tenant RBAC (`backend/app/modules/employer/tenant_rbac.py`, `router.py`, `service.py`, `job_service.py`, `billing_service.py`):**
      - *Cô lập Ứng viên vs Nhà tuyển dụng:* `resolve_employer_context` áp dụng deny-by-default — tài khoản Ứng viên thuần (không có bản ghi `employer_members` hoạt động) bị chặn `403 EMPLOYER_ACCESS_REQUIRED` trên toàn bộ API `/employer/*`.
      - *Cô lập Đa Doanh nghiệp (Anti-IDOR):* `employer_id` luôn trích xuất cứng từ JWT → `employer_members`, không bao giờ nhận từ client payload; mọi truy vấn tin tuyển dụng, lời mời, ví B2B và nhân sự đều phạm vi hóa theo `ctx.employer.id`.
      - *Phân quyền 5 cấp bậc & Chống leo thang đặc quyền:* `owner`, `hr_admin`, `recruiter`, `hiring_manager`, `interviewer` gắn qua `require_employer_permission(...)` trên từng endpoint; `hr_admin` không thể tạo/sửa `owner` (`403 PRIVILEGE_ESCALATION_FORBIDDEN`); mọi thành viên không thể tự sửa vai trò hoặc tự khóa chính mình (`400 SELF_MODIFICATION_FORBIDDEN`); ghi đầy đủ `audit_logs`.
      - API mới: `POST /api/v1/employer/auth/register`, `GET /api/v1/employer/me/context`, `GET/POST /api/v1/employer/team/members`, `PATCH /api/v1/employer/team/members/{member_id}`.
    - **Frontend Landing Entry, Standalone B2B Auth & Team RBAC UI:**
      - `LandingNavbar.tsx` & `LandingHomeContent.tsx`: Bổ sung nút **Nhà tuyển dụng** trên thanh điều hướng + khu vực **CareerOS Business** dẫn tới `/employer/register` và `/employer/login`.
      - `/employer/login` & `/employer/register`: Trang đăng nhập/đăng ký B2B độc lập (tách khỏi shell Ứng viên); `/employer/login` kiểm tra `/employer/me/context` ngay sau khi đăng nhập và tự động thu hồi phiên + báo lỗi rõ nếu người dùng đăng nhập bằng tài khoản Ứng viên.
      - `EmployerShell.tsx`, `EmployerPortalView.tsx`, `EmployerTeamPanel.tsx`: Cổng bảo vệ cô lập B2B (Access Gate), hiển thị badge vai trò nhân sự hiện tại, ẩn/hiện tab theo quyền RBAC thực tế, và tab **Nhân sự & Phân quyền** (ma trận 5 cấp bậc, form cấp tài khoản nhân sự nội bộ, danh sách nhân sự + đổi vai trò/khóa tài khoản).
    - **Kiểm chứng thực tế:** **208/208 backend pytest PASS** (bao gồm unit/security tests chống Candidate Access, Cross-Tenant IDOR, Privilege Escalation, Self-Modification), **Ruff 0 lỗi**, **46/46 trang Next.js build PASS** (0 lỗi TS/ESLint), xác minh live **5/5 bước trên trình duyệt** (Desktop `1280×800` & Mobile `375×812`): Landing `/` → `/employer/login` → `/employer/register` → `/employer` (badge `Chủ Doanh nghiệp (Owner)` + tab **Nhân sự & Phân quyền** hiển thị đúng `Trần Mạnh Hùng · Bạn · Đang hoạt động`), 0 lỗi console, 0 lỗi API, 0 tràn ngang Mobile.
  - **Giai đoạn 7 — Hoàn thiện Vòng đời Phỏng vấn → Trúng tuyển → Kết thúc HĐLĐ, Bảo vệ PII PDPL 2026 & Hardening Auth/Cache (`029_invitation_hired_start_date`, `030_invitation_employment_ended`):**
    - **Bảo mật phiên & Cô lập 2 chiều:** Bổ sung `UserClass.EMPLOYER` + `coerce_user_class` (`auth/schemas.py`, `auth/service.py`) và `"employer"` trong Zod `userClassSchema`; thêm `leeway=30` vào `jwt.decode` (`core/security.py`) chống lỗi `401` do lệch giờ đồng hồ; gọi `queryClient.clear()` khi đăng nhập/đăng xuất trên cả `/login` lẫn `/employer/login` và gắn `empId` vào query key để triệt tiêu rò rỉ cache giữa các công ty; chặn 2 chiều trong `DashboardShell.tsx` (tài khoản `employer` thuần không thể vào không gian Ứng viên `/dashboard`) và nâng cấp màn hình `401/403` trong `AdminShell.tsx` với nút chuyển tài khoản Admin 1 chạm.
    - **Thông báo & Phản hồi Phỏng vấn 2 chiều:** Sửa lỗi trừ đúp 2 lượt mời trong `EmployerService.send_invitation` (1 lời mời = đúng 1 lượt); bổ sung badge động (`N mới`) trên sidebar `Lời mời Phỏng vấn` và banner thông báo ngay đầu `/dashboard`; nâng cấp `/invitations` với ô nhập lời nhắn phản hồi (`candidate_note`), hiển thị lời nhắn HR, email/SĐT HR và nút **Hủy lịch & Ẩn lại SĐT**.
    - **Nghiệp vụ Trúng tuyển, Kinh nghiệm tự động, Khóa/Mở `Đang tìm việc` & Thu hồi PII (`029`, `030`):**
      - Ghi nhận `start_work_date` khi HR chốt Trúng tuyển → tự động thêm `Experience` vào hồ sơ ứng viên, tắt và làm mờ nút `Đang tìm việc` (`409 OPEN_TO_WORK_LOCKED_HIRED` phía Backend), đồng thời **tự động thu hồi PII (SĐT/Email/Họ tên đầy đủ)** trên cổng tuyển dụng `/employer` ngay sau khi chốt `hired` theo Luật BVDLCN 01/01/2026.
      - Đồng bộ 2 chiều trạng thái `employment_ended` (`Đã kết thúc làm việc / Hết hạn HĐLĐ`, `end_work_date`): khi ứng viên cập nhật `Đến ngày` ở Bước 2 (`/profile`) hoặc HR bấm **Kết thúc làm việc / Hết HĐLĐ** trên `/employer`, cả 2 bên tự động đồng bộ, khóa chống bật ngược `is_current=True`, tự khôi phục `open_to_work = True` (nếu đã đồng thuận PDPL) + thêm nút bật/tắt 1 chạm trên `/quick-profile` (`PATCH /api/v1/worker-dossier/me/open-to-work`).
      - Chuẩn hóa 100% nhãn ca làm việc sang tiếng Việt (`work-schedule.ts`, `format_shift_info_vi`) và ngữ nghĩa riêng biệt cho đủ 8 trạng thái (`invitation-status.ts`).
  - **Giai đoạn 8 — Đăng ký Nhà tuyển dụng 2 Bước, Tự động Trích xuất & Đối chiếu Giấy phép Kinh doanh (GPKD/ĐKKD) eKYC & Thanh Quy trình 6 Bước Khóa Phân tầng (`031_employer_kyc_gpkd`):**
    - **Database (`031_employer_kyc_gpkd`):** Bổ sung `legal_representative`, `business_sector`, `gpkd_file_name`, `gpkd_object_key`, `kyc_verification_method`, `kyc_ocr_result` (JSONB), `kyc_match_report` (JSONB) vào `employer_accounts`, cho phép trạng thái `draft` ở Bước 1 (`alembic check` **0 drift**, **81 bảng nghiệp vụ**).
    - **Động cơ eKYC GPKD thực (`backend/app/modules/employer/gpkd_kyc.py`):** Kiểm tra magic-bytes (`PDF/JPG/PNG/WebP ≤ 10 MB`), lưu riêng tư trong `backend/var/employer_kyc_docs/` (gitignored), trích xuất bằng `pypdf` + **Gemini Multimodal Vision** (hỗ trợ cả Giấy chứng nhận ĐKDN lẫn Giấy chứng nhận đăng ký hoạt động chi nhánh — đã kiểm chứng thực tế trên ảnh GPKD thật trả về chuẩn 100% MST, Tên chi nhánh, Người đứng đầu, Địa chỉ), đối chiếu tất định (`cross_match_gpkd`) từng trường → tự động bật `verified` nếu khớp đủ MST + Tên pháp lý + Người đại diện, hoặc báo sai lệch chi tiết từng trường kèm `POST /api/v1/employer/kyc/reverify`.
    - **Giao diện dẫn dắt 2 bước & 6 bước khóa phân tầng:** `/employer/register` gọn 4 trường tạo tài khoản đăng nhập (`POST /employer/auth/register-account`); `/employer` tái cấu trúc thanh quy trình 6 bước toàn chiều rộng không cắt chữ trên Desktop lẫn Mobile (**1. Hồ sơ & GPKD → 2. Nhân sự HR (🔒 Bước 1) → 3. Gói & Ví B2B (🔒 Bước 1) → 4. Tin tuyển & Lọc / 5. Tìm ứng viên / 6. Lời mời PV (🔒 Bước 3)**) + bảng đối chiếu GPKD 4 cột (`EmployerGpkdKycCard.tsx`); tối ưu responsive Landing Page 8/8 màn hình (`1440px` → `320px`).
    - **Kiểm chứng tổng thể cuối Phase 12:** Backend Ruff **0 lỗi**, **`pytest -q` 211/211 PASS**, `alembic check` **0 drift**, `verify_schema_integrity.py` **PASS (81 bảng)**, Frontend `tsc --noEmit` + ESLint **0 lỗi**, `next build` **46/46 trang PASS**, kiểm chứng trình duyệt Desktop & Mobile (`1440px` → `320px`) **0 lỗi console, 0 tràn ngang**.
