# P10.1 — Báo cáo Đối soát Baseline & Cấu trúc Hệ thống (`P10_BASELINE_REPORT.md`)

- **Commit SHA:** `6eec20a78738d29194ebc6dc02b50da451197428` (branch `main`, dirty working tree — xem `P10_GIT_AUDIT.md`)
- **Thời điểm kiểm toán:** `2026-12-15 09:02:00 +07:00`

## 1. Kiểm tra Sự tồn tại của Nguồn Tài liệu

| Tài liệu | Đường dẫn | Tồn tại |
|---|---|---|
| PRD Control Panel v1.2 | `docs/PRD_CP_v1.2.md` | **Có** |
| Architecture Control Panel v1.2 | `docs/ARCHITECTURE_CP_v1.2.md` | **Có** |
| UI/UX Spec Control Panel v1.2 | `docs/UI_UX_SPEC_CP_v1.2.md` | **Có** |
| Plan Control Panel v1.2 | `docs/PLAN_CP_v1.2.md` | **Có** |
| Career Taxonomy v1.2 | `docs/CAREER_TAXONOMY_CP_v1.2.md` | **Có** |
| UAT & DR Runbook v1.2 | `docs/UAT_AND_DR_RUNBOOK_CP_v1.2.md` | **Có** |
| Phase 10 Execution Plan v1.0 | `docs/21_Phase10_Enterprise_Execution_Plan_v1.0.md` | **Có** |

## 2. Đối soát các Sai lệch Số liệu (`GAP-01` .. `GAP-05` trong `21_Phase10`)

| Sai lệch | Báo cáo cũ | Thực tế xác minh trên SHA `6eec20a` | Kết luận |
|---|---|---|---|
| **GAP-01** (Alembic Head `017` vs `018`) | Một số đoạn ghi `017`, đoạn sau ghi `018` | `alembic heads` = `018_taxonomy_master_data (head)`, `alembic current` = `018_taxonomy_master_data (head)`, kế thừa trực tiếp `017_bilingual_content_engine`, `alembic check` = 0 drift | **Đã đối soát thống nhất (`018`)** |
| **GAP-02** (`49/51` bảng, `110/116` tests, `27/28` routes) | Số liệu tăng dần qua các phase không chốt cùng 1 SHA | **51 bảng domain** (+1 `alembic_version` = 52 bảng trong `public`), **116/116 pytest passed**, **26 `page.tsx`** (`next build` xuất `27` route + `28/28` static pages) | **Đã chốt thống nhất cùng 1 SHA** |
| **GAP-03** (`P9.10` AI Ops + Master Data) | Ghi Done cả AI Ops + Master Data | Master Data Taxonomy CRUD (`/admin/taxonomy`) **Implemented**; AI FinOps chuyên sâu (`/admin/ai-ops`, đối soát hóa đơn, cảnh báo 20%/25%) **Missing** — chỉ có KPI tổng trên `/admin` | **Tách AI FinOps sang `P10.7`** |
| **GAP-04** (`P9.12` Ready nhưng chưa test tiền thật) | Ký Local Go-Live Test | Chưa cấu hình `VCB_*` thật trong `.env`, chưa test giao dịch giá trị nhỏ thật, chưa có maker-checker khác người ở `approve_reconciliation` | **No-Go Production tự động — xử lý ở `P10.3`/`P10.4`** |
| **GAP-05** (Song ngữ chưa có E2E full route) | Kiểm thử thủ công + unit test | Không có file `playwright.config.*` hay `*.spec.ts` trong `frontend/`; `localized_content` & `translation_jobs` đang có `0` bản ghi trên DB | **Xử lý ở `P10.6`** |

## 3. Kiểm kê Cấu trúc Dự án Thực tế

### 3.1. Frontend (`frontend/`)
- **Phiên bản:** `next: ^15.3.3` (runtime `15.5.29`), `react: ^19.1.0`, `typescript: ^5.8.3`.
- **Kiến trúc:** Next.js 15 App Router (`frontend/src/app/`), 26 `page.tsx` routes, Middleware bảo vệ route tại `frontend/src/middleware.ts` (`34.2 kB`).
- **Design System:** Tailwind CSS + Shadcn/UI (`frontend/src/components/ui/`) + Lucide Icons + `next/font` (`Plus Jakarta Sans`, `JetBrains Mono`).
- **i18n:** `frontend/src/lib/i18n/` (`context.tsx` đồng bộ cookie + `localStorage` + `PATCH /api/v1/i18n/preferences`, các từ điển VI/EN tại `dictionaries/`).
- **Authentication:** `frontend/src/features/auth/` + `frontend/src/lib/api-client.ts` (auto-refresh Bearer token).
- **Admin Console:** `frontend/src/app/admin/*` (8 trang) + `frontend/src/features/admin/` (`AdminShell` lọc sidebar theo `GET /api/v1/admin/me/permissions`).

### 3.2. Backend (`backend/`)
- **Phiên bản:** `fastapi>=0.115.0`, `sqlalchemy[asyncio]>=2.0.36`, `alembic>=1.14.0`, `pydantic>=2.10.0`, `celery>=5.4.0`, Python runtime local `3.15.2` (CI dùng Python `3.12`).
- **16 Modules & Routers đã gắn trong `backend/app/main.py`:** `auth`, `profile`, `resume`, `career`, `portfolio`, `subscription`, `interview`, `salary`, `linkedin`, `analytics`, `learning`, `referral`, `admin`, `catalog`, `billing`, `i18n`, `taxonomy` (tổng **92 paths / 104 operations**).
- **AI Gateway:** `backend/app/modules/ai_gateway/` (Prompt Builder, Model Router, Fallback, `ai_usage_logs`).
- **Background Workers:** `backend/app/core/celery_app.py` (đăng ký `i18n.tasks`, `portfolio.tasks`, `subscription.tasks`). *Rủi ro:* Chưa chạy Celery Worker thực tế trên môi trường local/staging để xác minh end-to-end hàng đợi Redis.

### 3.3. Infrastructure (`infra/` & `.github/workflows/`)
- **Docker:** `infra/docker-compose.dev.yml`, `infra/docker-compose.prod.yml`, `backend/Dockerfile`, `frontend/Dockerfile`.
- **Database / Cache / Vector / Storage:** PostgreSQL (Supabase live `17.12`; `docker-compose.prod.yml` dùng `postgres:16-alpine`), Redis 7, Qdrant `v1.12.5`, Cloudflare R2 (`R2_*` đang `EMPTY` ở local `.env`), Supabase Auth (`SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_JWT_SECRET` = `SET`; `SUPABASE_SERVICE_ROLE_KEY` = `EMPTY`).
- **Monitoring & DR:** `infra/prometheus/prometheus.yml`, `alerts.yml`, `infra/grafana/dashboards/careeros-overview.json`, `infra/scripts/backup_db.sh`, `restore_db.sh`, `rollback_release.sh`, `preflight_prod.py`. *Rủi ro:* Chưa có biên bản diễn tập restore DB độc lập trên SHA hiện tại.
