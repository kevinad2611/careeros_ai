# CAREEROS AI — HỒ SƠ TỔNG THỂ DỰ ÁN & BẢN ĐỒ CODEBASE (TỪ ĐẦU ĐẾN HIỆN TẠI)

**Dự án:** CareerOS AI — Personal Career Operating System & Enterprise Control Panel  
**Ngày rà soát & tổng hợp:** 2026-12-16  
**Repository:** `https://github.com/kevinad2611/careeros_ai.git` (`main`)  
**Commit chuẩn hiện tại:** `cdbec33` (15 cột mốc commit chính từ khởi tạo MVP đến hết Enterprise Phase 10)  
**Kiến trúc:** FastAPI Modular Monolith + Next.js 15 App Router + PostgreSQL 17.12 (Supabase) + Redis/Celery + Qdrant + Cloudflare R2

---

## PHẦN 1 — LỊCH SỬ PHÁT TRIỂN TOÀN DỰ ÁN (MVP → PHASE 10)

| Giai đoạn | Commit | Cột mốc & Giá trị bàn giao thực tế |
|---|---|---|
| **MVP 1.0 (Phases 1–6)** | `51f5f95` | Khởi tạo nền tảng full-stack: Auth (Supabase), Profile, Resume ATS, Career Coach 12 tháng, Portfolio Website/PDF/QR, Subscription, AI Gateway, Infra Docker/Prometheus/Grafana (`001`–`007`). |
| **Phase 7 — Song ngữ & Cloud-Dev** | `29e6c3d` | Giao diện & AI output song ngữ VI/EN, đồng bộ Dashboard live, Supabase ES256/RLS. |
| **Core Polish & ATS Zero-Hallucination** | `20bae12`, `090d0df` | Avatar người dùng, hệ thống ngành nghề 3 cấp (`009`), Portfolio VI/EN độc lập (`010`), tạo CV chuẩn ATS không ảo tưởng, chấm điểm CV theo JD, kiểm soát quota AI 1:1, 3 gói dịch vụ & Pro Portfolio Analytics (`011`). |
| **Growth v2.1 Suite (P8.1–P8.7)** | `6126c06` | Triển khai trọn bộ 6 phân hệ Growth (`012`): AI Interview Coach, Salary Intelligence & Skill ROI, Learning Recommendations, Career Analytics (Health & Success Score), Referral Program, LinkedIn Import, và phân quyền 4 gói (`0 / 49k / 99k / 299k`). |
| **UI/UX, QA & Guided Wizards (P8.8–P8.13)** | `0712f31` → `4515fd8` | Sticky sidebar 288px, progress bar checklist 100%, QA 14 routes mobile/WCAG/VI-EN, Hồ sơ sự nghiệp Wizard 5 bước chống nhảy bước, Luồng CV 4 bước + lưu lịch sử chấm JD vào DB (`013`) + đồng bộ ngược đoạn sửa vào Hồ sơ cá nhân. |
| **Enterprise Control Panel v1.2** | `699c66b` | Xây dựng toàn bộ Platform Admin Console (`014`–`017`): RBAC 6 vai trò / 21 quyền deny-by-default, Plan Catalog & Versioning + Quota Ledger, Thanh toán Vietcombank P0 + VietQR + Đối soát 2 bước, Bilingual Content Engine bất đồng bộ, Feature Flags & Dynamic Config có rollback, Audit append-only. |
| **Taxonomy Master Data (P9.10)** | `57c086a`, `6eec20a` | Bảng Master Data ngành nghề (`018_taxonomy_master_data`, 77 node chuẩn `4 L1 / 14 L2 / 59 L3`), trang CRUD `/admin/taxonomy`, tìm nhanh 1 chạm trên app & fallback tĩnh an toàn cho CI. |
| **Enterprise Phase 10 (P10.1–P10.10)** | `cdbec33` | Kiểm toán baseline P10.1; Security Hardening (Maker-Checker `FOR UPDATE`, Step-Up MFA `aal2`, JWT `iss`/`aud`, Rate Limit động, Dev payment guard); Prometheus 6 alerts + `/health/dependencies` + script DR cách ly; Vietcombank CSV Statement Import + 8 test kiểm soát; Bilingual Profile hook + Retry API + Consent UI + Playwright E2E + `icon.svg`; AI FinOps (hợp nhất `quota_ledger` vào `require_ai_quota`, `/admin/ai-ops`, cảnh báo 20%/25%); Revenue Analytics (`/admin/revenue` + Finance CSV `Asia/Ho_Chi_Minh`); Thiết kế Multi-Org (`P10_ORG_FOUNDATION.md`); và bộ 3 báo cáo Release Gate (`P10.10`). |

---

## PHẦN 2 — BẢN ĐỒ TOÀN BỘ CODEBASE & ĐỒ THỊ TRI THỨC (GRAPHIFY)

### 2.1. Chỉ số Đồ thị Tri thức Codebase (Cập nhật ngày 2026-12-16 tại commit `cdbec33`)
- **Bản đồ Graphify:** `graphify-out/GRAPH_REPORT.md`, `graphify-out/graph.json`, `graphify-out/graph.html` *(gitignored trên máy local)*.
- **Phạm vi quét:** **451 files** (~339,343 từ).
- **Quy mô đồ thị:** **4,090 nodes · 14,016 edges · 165 communities** (`91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS`, độ tin cậy trung bình `0.89`).
- **Các Hub kiến trúc trung tâm (Top Community Hubs):**
  - *Backend Services:* `AdminService`, `ResumeService`, `ProfileService`, `AuthService`, `AIGatewayService`, `PlanCatalogService`, `TaxonomyMasterService`, `BilingualContentService`, `BillingService`, `subscription/service.py`, `career/service.py`, `interview/service.py`, `salary/service.py`, `linkedin/service.py`, `referral/service.py`, `quota.py`, `cv_builder.py`, `embeddings.py`.
  - *Frontend Hubs:* `ResumeAnalyzerWorkspace.tsx`, `CareerCoachWorkspace.tsx`, `AdminShell.tsx`, `useI18n`, `apiRequest`, `growth/hooks.ts`, `growth/api.ts`, `admin/api.ts`, `use-auth.ts`.

### 2.2. Sơ đồ Kiến trúc Tổng thể

```mermaid
flowchart LR
  subgraph FE["Frontend — Next.js 15 App Router (170 TS/TSX · 28 routes · 31 static pages)"]
    APP["App Routes: Dashboard, Profile 5-Step, Resume 4-Step, Career, Portfolio, Growth v2.1, Billing"]
    ADMIN["Control Panel (10 routes): /admin, /plans, /reconciliations, /revenue, /ai-ops, /taxonomy, /flags, /configs, /users, /audit"]
    PUB["Public: /, /login, /register, /p/[slug]"]
  end

  subgraph BE["Backend — FastAPI Modular Monolith (135 Python files · 19 modules · 110 API ops / 98 paths)"]
    CORE["Core: Supabase JWT (aal2) · RateLimit · Metrics · Celery · Exceptions"]
    M_MVP["MVP (6): auth · profile · resume · career · portfolio · subscription"]
    M_GRW["Growth (6): interview · salary · learning · analytics · referral · linkedin"]
    M_ENT["Enterprise CP (7): admin · catalog · billing · i18n · taxonomy · ai_gateway · audit"]
  end

  subgraph DATA["Data & Infra (13 infra files)"]
    PG[("PostgreSQL 17.12 (Supabase)\n52 tables (51 domain + alembic_version)\nHead: 018 · 0 Drift")]
    REDIS["Redis + Celery Worker"]
    QDRANT["Qdrant Vector DB (BGE-M3)"]
    R2["Cloudflare R2 Object Storage"]
    AI["AI Gateway: OpenAI / Claude / Gemini / Ollama"]
    OBS["Prometheus + Grafana + Sentry"]
  end

  FE -->|"REST /api/v1 + JWT"| BE
  BE --> PG
  BE --> REDIS
  BE --> QDRANT
  BE --> R2
  BE --> AI
  BE --> OBS
```

### 2.3. Kiểm kê Số lượng File Toàn Kho mã nguồn
| Khu vực | Đường dẫn | Quy mô thực tế |
|---|---|---|
| **Backend Source** | `backend/app/` | **135** file `.py` thuộc **19** domain modules + `core/` |
| **Backend Migrations** | `backend/alembic/versions/` | **18** file migration forward-only (`001` → `018`) |
| **Backend Tests** | `backend/tests/` | **26** file test (`test_*.py`) · **139/139 PASS** |
| **Frontend Source** | `frontend/src/` | **170** file `.ts`/`.tsx` · **10** feature modules · **28** `page.tsx` (**31** build pages) |
| **Frontend E2E** | `frontend/e2e/` | Playwright config + `bilingual.spec.ts` (**3/3 PASS** local) |
| **Infrastructure & CI** | `infra/`, `.github/workflows/` | **13** file infra (`alerts.yml`, `preflight_prod.py`, `rehearse_dr_isolated.sh`, backup/restore, Docker) + `ci.yml`, `deploy.yml` |
| **Documentation** | `docs/` | **50+** tài liệu kỹ thuật, kiểm toán Phase 10, `CAREEROS_CP_v1.2_MASTER_CONSOLIDATED.md`, `DATABASE_SCHEMA_CURRENT.md` & `.sql` |

---

## PHẦN 3 — KIỂM KÊ CHI TIẾT BACKEND (19 MODULES · 110 API OPERATIONS)

- **Core Platform (`backend/app/core/`):**
  - `security.py`: Xác thực Supabase JWT (HS256/ES256/JWKS), trích xuất `aal`/`amr`/`mfa_verified_at` chống giả mạo MFA từ client, cưỡng chế `iss`/`aud` khi `APP_ENV=production`.
  - `rate_limit.py` & `config.py`: Giới hạn động (`Billing: 10 đơn/giờ/user`, `Admin: 120 req/phút/user`).
  - `metrics.py`: Prometheus counters/gauges (`careeros_dependency_up`, `careeros_payment_reconciliation_mismatch_total`, `careeros_translation_jobs_failed_total`, `careeros_ai_gateway_failures_total`).
  - `celery_app.py`: Đăng ký 3 task modules + cấu hình broker non-blocking.
- **19 Domain Modules (`backend/app/modules/`):**
  - *MVP:* `auth`, `profile`, `resume`, `career`, `portfolio`, `subscription` (`quota.py` đã hợp nhất `quota_ledger.py` dùng `SELECT ... FOR UPDATE`, chống trừ trùng retry, tự hoàn lượt khi lỗi).
  - *Growth v2.1:* `interview`, `salary`, `learning`, `analytics`, `referral`, `linkedin`.
  - *Control Panel & Platform:* `admin` (RBAC 6 roles / 21 permissions, Step-Up MFA `aal2`, AI Ops `/ai-ops/summary`, Revenue Analytics `/revenue/summary` & `/revenue/export`), `catalog` (Plan versioning & `quota_ledger`), `billing` (Vietcombank P0, VietQR, CSV statement import, Maker-Checker `FOR UPDATE`), `i18n` (Bilingual Content Engine VI→EN + retry API + consent audit), `taxonomy` (Master Data 3 cấp CRUD), `ai_gateway` (multi-provider routing + fallback + cost log), `audit`.
- **Tương thích ngược `/api/v1`:** **110 operations trên 98 paths**, 0 breaking changes.

---

## PHẦN 4 — KIỂM KÊ CHI TIẾT FRONTEND (28 ROUTES · 31 BUILD PAGES)

- **10 Feature Modules (`frontend/src/features/`):** `auth`, `dashboard`, `profile`, `resume`, `career`, `portfolio`, `subscription`, `growth`, `marketing`, `admin`.
- **Phân bổ 28 Routes chính (`page.tsx`):**
  - *Public & Auth (5):* `/`, `/login`, `/register`, `/forgot-password`, `/verify-email` + `/p/[slug]` (Portfolio công khai).
  - *Core & Growth Workspace (12):* `/dashboard`, `/profile` (5-step wizard + `BilingualConsentCard`), `/resume` (4-step ATS + JD match history + sync profile), `/career`, `/portfolio`, `/billing`, `/billing/result`, `/interview`, `/salary`, `/learning`, `/analytics`, `/referral`.
  - *Enterprise Control Panel (10):* `/admin`, `/admin/plans`, `/admin/reconciliations` (+ CSV import), `/admin/revenue` (+ Finance CSV export), `/admin/ai-ops` (+ 20%/25% cost alerts), `/admin/taxonomy`, `/admin/flags`, `/admin/configs`, `/admin/users`, `/admin/audit`.
- **Chuẩn UX & Đa ngôn ngữ:** Hỗ trợ 100% VI/EN (`vi`/`en` dictionaries + dynamic bilingual engine), WCAG 2.1 AA, responsive desktop/mobile, brand icon `frontend/src/app/icon.svg` (0 lỗi 404 console).

---

## PHẦN 5 — CẤU TRÚC DATABASE LIVE (POSTGRESQL 17.12 · 0 SCHEMA DRIFT)

- **Nguồn xác minh:** Trích xuất read-only trực tiếp từ live PostgreSQL (`docs/DATABASE_SCHEMA_CURRENT.md` và `docs/database_schema_current.sql`).
- **Thông số chính xác:**
  - **Engine:** PostgreSQL `17.12` (Supabase, 64-bit Linux).
  - **Alembic Head = Current:** `018_taxonomy_master_data` (**18 migrations** `001` → `018`, 1 head duy nhất).
  - **Tổng số bảng (`public`):** **52 bảng** (**51 bảng nghiệp vụ** + `1` `alembic_version`).
  - **Đối soát ORM (`Base.metadata`) vs Live DB:** **51/51 khớp 100% — 0 Schema Drift**.
  - **Chi tiết ràng buộc:** **592 cột · 67 Foreign Keys · 29 Unique Constraints · 29 Check Constraints · 145 Indexes**.
- **Chiến lược dữ liệu:** UUID PK, UTC `TIMESTAMPTZ` lưu trữ (hiển thị `Asia/Ho_Chi_Minh` cho Finance), Soft Delete (`deleted_at`), bảng kiểm toán append-only (`admin_audit_events`, `audit_logs`).

---

## PHẦN 6 — BẰNG CHỨNG KIỂM THỬ & RỦI RO CÒN TỒN ĐỌNG (TRUNG THỰC 100%)

### 6.1. Kết quả Kiểm thử Thực tế
| Hạng mục | Lệnh kiểm chứng | Kết quả |
|---|---|---|
| **Backend Lint** | `ruff check .` | **PASS (0 lỗi)** |
| **Backend Tests** | `pytest -q` | **139/139 PASS (`29.54s`)** |
| **Frontend Typecheck & Lint** | `npx tsc --noEmit` & `npm run lint` | **PASS (0 lỗi)** |
| **Frontend Build** | `npm run build` | **PASS (31/31 trang tĩnh)** |
| **Playwright E2E Local** | `npm run test:e2e` | **3/3 PASS (`2.9s`, 0 console error)** |
| **Database Drift Check** | `alembic current/heads` + ORM diff | **PASS (`018`, 0 drift)** |

### 6.2. Các Hạng mục Còn tồn đọng / Production Blockers
| Mức độ | Mã / Hạng mục | Thực trạng & Nguyên nhân | Cách xử lý bắt buộc |
|---|---|---|---|
| **PROD BLOCKER** | **B3 — Diễn tập Backup/Restore DR** | Máy Windows local thiếu `docker`/`pg_dump`/`psql`/`openssl`. | Chạy `bash infra/scripts/rehearse_dr_isolated.sh` trên Staging/VPS Linux để đo thực tế `RPO ≤ 24h`, `RTO ≤ 4h`. |
| **PROD BLOCKER** | **C4 — Nghiệm thu Vietcombank tiền thật** | Đã pass 8/8 kịch bản unit/sandbox nhưng chưa nạp `VCB_*` thật và chưa có giao dịch thật được Finance duyệt. | Nạp `.env.production` thật, chạy 1 giao dịch mệnh giá nhỏ, nhập sao kê CSV & nghiệm thu Maker-Checker 2 tài khoản cùng Finance. |
| **MEDIUM** | **GitHub Actions Deploy Secrets** | Job `Build & Push Docker Images` / `deploy.yml` cần đủ Repository Secrets (`NEXT_PUBLIC_*`, VPS SSH, GHCR). | Rà soát & nạp đủ Secrets trên GitHub repo trước khi chạy deploy tự động. |
| **MEDIUM** | **Playwright E2E Full Flow + Celery Worker** | Local không chạy Redis/Celery Worker nên chưa chạy E2E luồng dịch bất đồng bộ có đăng nhập. | Chạy `npm run test:e2e` trên Staging có Redis + Celery Worker đang hoạt động. |
| **LOW** | **Tỉ giá AI FinOps & MRR động** | `usd_to_vnd_rate` mặc định `25,000`; MRR ánh xạ theo giá duyệt hiện hành (`99k`/`299k`). | Nối vào `config_versions` và `plan_versions.price_vnd` ở đợt cải tiến sau Go-Live. |

---

## PHẦN 7 — LỘ TRÌNH TRIỂN KHAI TIẾP THEO

1. **Staging Rollout (`v1.2.0-rc1` — ĐÃ ĐẠT GO):**
   - Kiểm tra GitHub Actions CI xanh cho commit mới nhất → gắn tag `v1.2.0-rc1`.
   - Nạp cấu hình môi trường theo `.env.production.example` và chạy `python infra/scripts/preflight_prod.py` đạt `0 FAIL`.
   - Hoàn tất 2 bằng chứng vận hành **B3 (DR Rehearsal)** và **C4 (Vietcombank Real-Money + Finance Sign-Off)**.
2. **Production Commercial Launch (`v1.2.0`):**
   - Hoàn tất chữ ký trong `docs/phase10/P10_GO_NO_GO.md` (Product Owner, Finance Owner, Operations/SRE Lead).
   - Giữ 4 gói chuẩn (`0 / 49k / 99k / 299k`), bật Vietcombank P0, giữ tắt 4 cổng phụ cho tới khi có merchant onboarding + sandbox test riêng.
3. **Phase 11 — Enterprise Multi-Organization & Scale (Sau Gate 3/4: 5.000–10.000 Paying Users):**
   - Hiện thực hóa đặc tả `docs/phase10/P10_ORG_FOUNDATION.md` (`022_organization_foundation`, 8 bảng, `/api/v2/organizations/*`, Tenant Isolation & Candidate Data Sovereignty sau đánh giá pháp lý Nghị định 13/2023/NĐ-CP).
   - Load test 20+ concurrent AI quota requests trên PostgreSQL Production và kích hoạt Qdrant RAG pipeline quy mô lớn.

---

## PHẦN 8 — DANH MỤC TÀI LIỆU THAM CHIẾU CHÍNH TRONG REPOSITORY

- **Bộ đặc tả v1.2 hợp nhất:** `docs/CAREEROS_CP_v1.2_MASTER_CONSOLIDATED.md` (hợp nhất toàn văn 6 file `*CP_v1.2.md`).
- **Cấu trúc Database live:** `docs/DATABASE_SCHEMA_CURRENT.md` & `docs/database_schema_current.sql`.
- **Hồ sơ kiểm toán & nghiệm thu Phase 10:** `docs/phase10/P10.1_FULL_AUDIT_REPORT.md`, `docs/phase10/P10_ORG_FOUNDATION.md`, `docs/phase10/P10_FINAL_ARCHITECTURE_REVIEW.md`, `docs/phase10/P10_RELEASE_READINESS_REPORT.md`, `docs/phase10/P10_GO_NO_GO.md`.
- **Bản đồ đồ thị mã nguồn (local):** `graphify-out/GRAPH_REPORT.md` & `graphify-out/graph.html`.
