# CAREEROS AI — HỒ SƠ TỔNG THỂ DỰ ÁN DUY NHẤT (SINGLE LIVING MASTER DOSSIER)

> **QUY TẮC QUẢN TRỊ TÀI LIỆU DUY NHẤT (SINGLE-FILE GOVERNANCE):**  
> Đây là **tệp hồ sơ tổng hợp duy nhất xuyên suốt toàn bộ vòng đời phát triển dự án CareerOS AI** (từ MVP 1.0 → v2.0 → Phase 11 → thương mại hóa Production). Mọi cập nhật tính năng mới, sửa lỗi, thay đổi kiến trúc, kiểm thử, đối soát bảo mật và trạng thái Go-Live **phải được cập nhật trực tiếp vào tệp này** (đặc biệt tại Phần 1, Phần 6 và Phần 7) để tránh tạo nhiều file báo cáo rời rạc.

- **Dự án:** CareerOS AI — Personal Career Operating System (Đa ngành nghề) & Enterprise Control Panel
- **Repository:** `https://github.com/kevinad2611/careeros_ai.git` (`main`)
- **Ngày cập nhật gần nhất:** 2026-12-20
- **Commit baseline đã push gần nhất:** `217c08b` (+ bản đồng bộ bảo mật `payOS` & chuẩn hóa Chức danh Chuẩn `/admin/job-roles` vừa nghiệm thu local)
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
