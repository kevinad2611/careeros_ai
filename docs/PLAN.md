# CareerOS AI — Iterative Execution Roadmap (PLAN)

- **Phiên bản:** MVP 1.0 + Growth v2.1 — Rev P8.13 (32 bảng DB `013_resume_jd_matches (head)` · 20 Frontend routes · 84/84 unit tests passed)
- **Nguyên tắc chia nhỏ:** Mỗi task (`- [ ]`) được thiết kế vừa gọn cho **1 phiên làm việc (1 Context Window)** của Google Antigravity Agent, có đầu ra cụ thể và tiêu chí tự kiểm chứng (Self-Verification) rõ ràng để đảm bảo chất lượng mã nguồn cao nhất và không hallucinate.

---

## Phase 1: Infrastructure, Monorepo Setup & Core Config
*Mục tiêu: Dựng khung dự án hoàn chỉnh chạy được local bằng Docker Compose với đầy đủ dịch vụ nền tảng và CI cơ bản.*

- [x] **P1.1 — Khởi tạo Monorepo & Cấu hình chung**
  - *Deliverable:* Tạo cấu trúc thư mục `frontend/`, `backend/`, `infra/`, `docs/`, `.gemini/GEMINI.md`, `.gitignore`, `.env.example` (liệt kê đủ biến Postgres, Redis, Qdrant, Cloudflare R2, Supabase Auth, AI Keys, VNPay/MoMo, Sentry).
  - *Verify:* Cấu trúc thư mục khớp 100% `ARCHITECTURE.md`; không có secret thật trong repo.

- [x] **P1.2 — Khởi tạo Frontend Skeleton (Next.js 15 + Shadcn/UI)**
  - *Deliverable:* Setup Next.js 15 App Router, TypeScript (`strict: true`), Tailwind CSS, Shadcn/UI, Lucide Icons, TanStack Query, Zod, `next/font` (`Plus Jakarta Sans` + `JetBrains Mono`), thiết lập toàn bộ Design Tokens màu sắc trong `globals.css` & `tailwind.config.ts`.
  - *Verify:* `npx tsc --noEmit`, `npm run lint`, `npm run build` pass 100%.

- [x] **P1.3 — Khởi tạo Backend Skeleton (FastAPI Modular Monolith)**
  - *Deliverable:* Setup `pyproject.toml` (FastAPI, SQLAlchemy 2.0 Async, asyncpg, Alembic, Pydantic v2, Celery, Redis, boto3, qdrant-client, ruff, pytest), `app/main.py` với `GET /api/v1/health`, `app/core/config.py`, `database.py`, `exceptions.py`, `rate_limit.py`, cấu trúc thư mục 8 modules.
  - *Verify:* `ruff check .`, `pytest` pass bài test `/api/v1/health`.

- [x] **P1.4 — Docker Compose DEV & Hạ tầng Storage/Vector/Monitoring**
  - *Deliverable:* `infra/docker-compose.dev.yml` (PostgreSQL 16, Redis 7, Qdrant, Ollama, FastAPI, Celery Worker, Next.js), kết nối Cloudflare R2 client (`core/storage.py`), Qdrant + BGE-M3 client (`core/vector.py`), tích hợp Sentry SDK & Prometheus `/metrics` endpoint + cấu hình Grafana cơ bản.
  - *Verify:* `docker compose -f infra/docker-compose.dev.yml up -d` khởi động thành công tất cả service; `/health` và `/metrics` trả HTTP 200.

- [x] **P1.5 — GitHub Actions CI Pipeline**
  - *Deliverable:* Tạo `.github/workflows/ci.yml` tự động chạy cho mọi PR: Frontend (`tsc`, `lint`, `build`) và Backend (`ruff`, `pytest`, kiểm tra Alembic migration).
  - *Verify:* Workflow YAML hợp lệ, các lệnh chạy pass ở local.

---

## Phase 2: Database Migrations (`001`->`007`) & Auth/Profile Module (`SF-01`, `SF-02`)
*Mục tiêu: Hoàn thiện toàn bộ 16 bảng PostgreSQL theo đúng thứ tự DDD v1.0, hoàn tất xác thực người dùng và quản lý hồ sơ.*

- [x] **P2.1 — SQLAlchemy Models & Alembic Migrations `001` đến `004`**
  - *Deliverable:* Khai báo models và viết 4 migration có đủ `upgrade()`/`downgrade()`: `001_users` (`users`), `002_profiles` (`user_profiles`, `experiences`, `educations`, `certifications`, `skills`, `user_skills`), `003_resume` (`resumes`, `resume_analysis`), `004_portfolio` (`portfolios`).
  - *Verify:* Chạy `alembic upgrade head` -> `alembic downgrade base` -> `alembic upgrade head` không lỗi.

- [x] **P2.2 — SQLAlchemy Models & Alembic Migrations `005` đến `007`**
  - *Deliverable:* Khai báo models và viết 3 migration tiếp theo: `005_career` (`career_roadmaps`, `skill_gaps`), `006_subscription` (`subscriptions`, `payments`), `007_audit` (`ai_usage_logs`, `audit_logs`); viết `audit/service.py` dùng chung.
  - *Verify:* Kiểm tra đủ 16 bảng, đủ UUID PK, JSONB, TIMESTAMPTZ UTC, FK và Indexes trong PostgreSQL 16; `upgrade`/`downgrade` pass.

- [x] **P2.3 — Backend SF-01 Authentication (FR-001..FR-005)**
  - *Deliverable:* Tích hợp Supabase Auth vào `modules/auth/` với đầy đủ endpoints `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `POST /auth/verify-email`, `POST /auth/forgot-password`, `POST /auth/reset-password`; tự động khởi tạo `user_profiles` và gói `free` trong `subscriptions` khi đăng ký; áp dụng Redis Rate Limiting & ghi `audit_logs`.
  - *Verify:* Unit & Integration tests cho đủ FR-001..FR-005 pass (`pytest`).

- [x] **P2.4 — Frontend SF-01 Auth UI & API Client**
  - *Deliverable:* Xây dựng `src/lib/api-client.ts` (tự động gắn Bearer token + auto-refresh khi 401), middleware bảo vệ route `(dashboard)`, và các màn hình `/login`, `/register`, `/verify-email`, `/forgot-password` validate bằng Zod theo `UI_UX_SPEC.md`.
  - *Verify:* `tsc`, `lint` pass; test trực tiếp luồng đăng ký -> đăng nhập -> refresh -> đăng xuất trên browser.

- [x] **P2.5 — Backend SF-02 User Profile (FR-006..FR-010)**
  - *Deliverable:* Hoàn thiện `GET /api/v1/users/profile` và `PUT /api/v1/users/profile` hỗ trợ cập nhật đồng bộ thông tin cá nhân, `experiences`, `educations`, `skills`/`user_skills`, `certifications`, tự động tính `completeness_score` và chuẩn hóa tên kỹ năng.
  - *Verify:* Integration tests CRUD đầy đủ 5 phần hồ sơ, kiểm tra chống IDOR, response `< 2s`.

- [x] **P2.6 — Frontend SF-02 User Profile Builder**
  - *Deliverable:* Xây dựng màn hình `/profile` gồm Progress Bar hoàn thiện hồ sơ và 5 tab (Thông tin cá nhân, Kinh nghiệm, Học vấn, Kỹ năng, Chứng chỉ) với Shadcn Forms, Zod validation, Toast notification và Empty States.
  - *Verify:* `tsc`, `lint` pass; dữ liệu lưu và hiển thị chính xác sau reload trên cả Desktop và Mobile.

---

## Phase 3: AI Gateway & Core UI Layout
*Mục tiêu: Xây dựng hạ tầng AI Gateway chịu lỗi (Prompt Builder, Router, Fallback, Validator) và bộ khung giao diện Dashboard + Landing Page.*

- [x] **P3.1 — Backend AI Gateway Core (Prompt Builder, Router, Fallback, Validator)**
  - *Deliverable:* Xây dựng `modules/ai_gateway/`:
    - Prompt Builder chuẩn 6 phần (`ROLE`, `CONTEXT`, `TASK`, `CONSTRAINTS`, `OUTPUT_SCHEMA`, `VALIDATION`).
    - Provider Adapters cho `GPT-5`, `Claude`, `Gemini`, `Ollama`.
    - Model Router đúng bảng phân công và cơ chế **Fallback tự động (`GPT-5` lỗi/timeout -> `Claude`)**.
    - Pydantic Output Validator (JSON Output Only) + ghi log vào `ai_usage_logs`.
  - *Verify:* Unit tests mock provider thành công, mock `GPT-5` lỗi chứng minh tự động chuyển sang `Claude` và ghi `fallback_used = true` trong `ai_usage_logs`.

- [x] **P3.2 — Qdrant Vector Seeding & BGE-M3 Embedding Service**
  - *Deliverable:* Triển khai service tạo embedding BGE-M3 và script seed bộ dữ liệu chuẩn kỹ năng (`role_skill_benchmarks`) cho 5 User Classes (`IT Support`, `OT Engineer`, `Data Analyst`, `Engineer`, `IT Manager`) vào Qdrant.
  - *Verify:* Truy vấn semantic search trả về top-K kỹ năng chính xác trong `< 300ms`.

- [x] **P3.3 — Frontend Core App Shell, Shared UX Components & Landing Page**
  - *Deliverable:*
    - Landing Page (`/`) đầy đủ Hero, 4-Step Workflow, 5 User Class Tabs, Pricing Free vs 99k VNĐ.
    - `(dashboard)/layout.tsx` (Sidebar 260px + Mobile Sheet Drawer + Topbar + Quota Indicator + `error.tsx` Error Boundary).
    - Shared UX components: `AiProgressStepper`, `EmptyState`, `QuotaBanner`, `UpgradePaywallModal`.
  - *Verify:* `tsc`, `lint`, `build` pass; kiểm tra responsive Desktop/Mobile và WCAG contrast.

- [x] **P3.4 — Frontend Career Dashboard (`/dashboard`)**
  - *Deliverable:* Màn hình Dashboard tổng hợp 4 KPI Cards (Latest ATS Score, AI Quota Gauge, Career Roadmap Progress, Portfolio Status), Quick Start Checklist cho user mới và Recent Activity.
  - *Verify:* `tsc`, `lint` pass; hiển thị chuẩn cả trạng thái Skeleton, Empty State và có dữ liệu.

---

## Phase 4: Core AI Features (`SF-03`, `SF-04`, `SF-05`)
*Mục tiêu: Hiện thực hóa toàn bộ 3 tính năng AI tạo giá trị cốt lõi bám sát KPI < 10s và 3 kịch bản UAT đầu tiên.*

- [x] **P4.1 — Backend SF-03 Resume Upload & Parser (FR-011, FR-012)**
  - *Deliverable:* `POST /api/v1/resume/upload`, `GET /api/v1/resume`, `GET /api/v1/resume/{id}`; kiểm tra magic bytes PDF/DOCX (`≤ 10MB`), lưu Cloudflare R2, trích xuất text tiếng Việt/Anh bằng `pymupdf` & `python-docx`, lưu bảng `resumes`.
  - *Verify:* Integration tests với file PDF thật, DOCX thật, file quá dung lượng (413) và file giả mạo định dạng (422).

- [x] **P4.2 — Backend SF-03 AI Resume Analyzer (FR-013..FR-015)**
  - *Deliverable:* `POST /api/v1/resume/analyze` đi qua AI Gateway (`GPT-5`, fallback `Claude`), trả về `ats_score` (0–100), `score_breakdown`, `summary`, `extracted_skills`, `strengths`, `weaknesses`, `recommendations`, lưu `resume_analysis`.
  - *Verify:* Output pass strict Pydantic schema; latency `< 10s`; test đủ FR-013..FR-015.

- [x] **P4.3 — Frontend SF-03 AI Resume Analyzer (`/resume`)**
  - *Deliverable:* Dropzone Upload PDF/DOCX, bảng lịch sử CV, `AiProgressStepper`, Bento Grid kết quả (ATS Score Gauge, Summary, Extracted Skills + nút Sync to Profile, Strengths/Weaknesses, Recommendations).
  - *Verify:* `tsc`, `lint` pass; chạy end-to-end kịch bản **UAT-01**.

- [x] **P4.4 — Backend SF-04 AI Career Coach (FR-016..FR-018)**
  - *Deliverable:* `POST /api/v1/career/roadmap` (`GPT-5`, fallback `Claude`, đảm bảo **≥ 12 hành động** phân bổ 12 tháng + Certification Suggestions), `POST /api/v1/career/skill-gap` (`Gemini`, fallback `Claude`, kết hợp Qdrant + BGE-M3), `GET /api/v1/career/roadmap`, cập nhật trạng thái hoàn thành milestone.
  - *Verify:* Validator chặn nếu `< 12` hành động; latency `< 10s`; `pytest` pass đủ FR-016..FR-018.

- [x] **P4.5 — Frontend SF-04 AI Career Coach (`/career`)**
  - *Deliverable:* Form chọn Current Role -> Target Role, giao diện 12-Month Career Roadmap theo 4 Quý có checkbox tiến độ, Skill Gap Matrix (Matched vs Missing + Priority badges), thẻ Certification Suggestions.
  - *Verify:* `tsc`, `lint` pass; chạy end-to-end kịch bản **UAT-02**.

- [x] **P4.6 — Backend SF-05 Portfolio Generator, PDF & QR Code (FR-019..FR-021)**
  - *Deliverable:* `POST /api/v1/portfolio/generate` (`Claude` qua AI Gateway + fallback, hỗ trợ 4 templates: `it_professional`, `data_analyst`, `engineer`, `manager` và tùy chọn `language: "vi" | "en"`), `GET /api/v1/portfolio`, `GET /api/v1/portfolio/public/{slug}` (Public); sinh **PDF Portfolio A4** (`fpdf2` với font Unicode TTF hỗ trợ đầy đủ dấu tiếng Việt & tiêu đề mục VI/EN) và **QR Code** (`qrcode`) lưu lên Cloudflare R2 (hoặc `.local_storage/` ở dev).
  - *Verify:* Integration test tạo đủ 4 templates, kiểm tra file PDF tải mở được không lỗi font cho cả VI & EN, QR Code giải mã đúng Public URL.

- [x] **P4.7 — Frontend SF-05 Portfolio Builder (`/portfolio`) & Public Website (`/p/[slug]`)**
  - *Deliverable:* Màn hình chọn 4 Template, cấu hình slug, Live Preview Desktop/Mobile, nút Copy Public URL, Download PDF, Dialog QR Code + Download PNG; xây dựng trang Public SSR `/p/[slug]` cho cả 4 template.
  - *Verify:* `tsc`, `lint`, `build` pass; mở `/p/[slug]` ở tab ẩn danh load `< 2s`; hoàn tất kịch bản **UAT-03**.

---

## Phase 5: Billing & Quota (`SF-06 Subscription Management`)
*Mục tiêu: Hoàn thiện cơ chế kiếm tiền (Free 5 lượt/tháng vs Premium 99.000 VNĐ/tháng qua VNPay & MoMo), kiểm soát Quota chặt chẽ và bảo đảm độ tin cậy giao dịch.*

- [x] **P5.1 — Backend AI Quota Guard & Subscription Status (FR-022, FR-025)**
  - *Deliverable:* `GET /api/v1/subscription/status` và FastAPI Dependency `require_ai_quota` áp dụng lên toàn bộ AI endpoints (`SF-03`, `SF-04`, `SF-05`). Đếm chính xác lượt thành công trong tháng UTC từ `ai_usage_logs`; chặn Free user tại lượt thứ 6 bằng HTTP `402 Payment Required` (`code: "AI_QUOTA_EXCEEDED"`); cho phép Premium không giới hạn.
  - *Verify:* Integration test chứng minh user Free gọi 5 lượt thành công -> lượt 6 bị chặn HTTP 402; user Premium vượt qua lượt 6 bình thường.

- [x] **P5.2 — Backend VNPay & MoMo Checkout + Webhooks + Retry/Audit (FR-023, FR-024)**
  - *Deliverable:* `POST /api/v1/subscription/checkout`, `POST /api/v1/subscription/webhook/vnpay` (HMAC-SHA512), `POST /api/v1/subscription/webhook/momo` (HMAC-SHA256); xác minh số tiền `99000` VND, chống xử lý trùng (`idempotency_key` + row lock), Celery task retry tối đa 5 lần nếu đồng bộ lỗi, nâng cấp `subscriptions` lên `premium` (30 ngày) và ghi `audit_logs`.
  - *Verify:* Unit & Integration tests với payload mẫu VNPay/MoMo (chữ ký hợp lệ, chữ ký giả bị từ chối 403, gọi webhook lặp 2 lần vẫn idempotent).

- [x] **P5.3 — Frontend Subscription, Checkout & Quota Paywall (`/billing`, `/billing/result`)**
  - *Deliverable:* Trang `/billing` (Plan Comparison Free vs Premium 99k, chọn VNPay/MoMo, Billing History table), trang `/billing/result` (polling trạng thái giao dịch), kết nối `QuotaBanner` (cảnh báo khi còn 1/5) và `UpgradePaywallModal` (tự bật khi nhận HTTP 402).
  - *Verify:* `tsc`, `lint` pass; chạy end-to-end kịch bản **UAT-04** trên sandbox VNPay & MoMo.

---

## Phase 6: QA, Security/Performance Audit (STS v1.0) & Production Deployment (Runbook v1.0)
*Mục tiêu: Kiểm định chất lượng theo STS v1.0, đạt chuẩn bảo mật/chịu tải và triển khai Production sẵn sàng đón 1.000 người dùng đầu tiên.*

- [x] **P6.1 — Automated Test Suite & Security Audit (OWASP Top 10)**
  - *Deliverable:* Đạt độ phủ test cho toàn bộ 6 phân hệ (`SF-01..SF-06`), rà soát và kiểm thử bảo mật: JWT expiry/revocation, IDOR trên mọi resource, Rate Limiting Redis, MIME magic bytes check, CORS whitelist, Security Headers, HMAC webhook verification, không lộ secrets.
  - *Verify:* Toàn bộ `pytest`, `ruff`, `tsc`, `lint` xanh 100%; hoàn tất checklist OWASP Top 10 không còn lỗ hổng Critical/High.

- [x] **P6.2 — Performance & Load Testing (STS v1.0: 100–500 Concurrent Users)**
  - *Deliverable:* Hoàn thiện kịch bản `backend/tests/load/locustfile.py` mô phỏng 100 -> 500 concurrent users trên môi trường UAT (Hetzner VPS); tối ưu DB indexes, connection pool và Redis caching nếu p95 vượt ngưỡng.
  - *Verify:* Báo cáo Load Test đạt chuẩn: **API CRUD < 2s**, **AI Response < 10s**, **Error Rate < 1%**.

- [x] **P6.3 — UAT Sign-off (4 Core Scenarios)**
  - *Deliverable:* Thực thi và ghi biên bản kiểm thử chấp nhận cho 4 kịch bản UAT trên môi trường UAT (`UAT-01 Resume Analysis`, `UAT-02 Career Roadmap & Skill Gap`, `UAT-03 Portfolio Generation`, `UAT-04 Subscription Upgrade`) đại diện đủ 5 User Classes.
  - *Verify:* 100% Acceptance Criteria trong `PRD.md` (FR-001..FR-025) đạt trạng thái Pass.

- [x] **P6.4 — Production Infra, CI/CD Deploy & Monitoring (Hetzner + Cloudflare)**
  - *Deliverable:* `infra/docker-compose.prod.yml`, `.github/workflows/deploy.yml`, cấu hình Cloudflare CDN + WAF + TLS 1.3 Full Strict, dashboard Grafana + alert rules (Availability < 99%, Error Rate > 1%, API p95 > 2s, AI p95 > 10s), kết nối Sentry Production.
  - *Verify:* Pipeline deploy tự động lên Hetzner VPS thành công; truy cập domain production HTTPS hoạt động ổn định.

- [x] **P6.5 — Backup, Rollback & Disaster Recovery Drill (RPO 24h / RTO 4h)**
  - *Deliverable:* Kích hoạt cronjob `infra/scripts/backup_db.sh` (backup PostgreSQL hàng ngày mã hóa lên R2, retention 7 ngày), bật R2 Bucket Versioning, chạy diễn tập thực tế `restore_db.sh` trên instance staging và kiểm thử rollback Docker image + `alembic downgrade`.
  - *Verify:* Khôi phục thành công DB từ bản backup R2 trong thời gian thực tế **< 4 giờ (RTO)**, dữ liệu toàn vẹn khớp điểm backup gần nhất (**RPO ≤ 24h**).

---

## Phase 7: Local Cloud-Dev Stabilization & Live Smoke Testing (Cách B — Supabase Cloud)
*Mục tiêu: Vận hành và kiểm thử thực tế hệ thống trên máy local Windows không cài Docker (dùng Supabase Cloud Free Tier cho PostgreSQL + Auth) và hoàn thiện độ ổn định trước khi chuyển sang UAT.*

- [x] **P7.1 — GitHub Sync & Local Dev Bootstrap**
  - *Deliverable:* Đẩy toàn bộ mã nguồn MVP 1.0 (Phases 1–6) lên repository `https://github.com/kevinad2611/CareerOS_AI.git` (commit `51f5f95`), thiết lập Python venv (`backend/.venv`), Node dependencies (`frontend/node_modules`) và file cấu hình `.env`, `backend/.env`, `frontend/.env.local` (được gitignore).
  - *Verify:* Backend (`uvicorn` cổng `8000`) và Frontend (`next dev` cổng `3000`) khởi chạy ổn định; `/api/v1/health` trả về `200 OK`.

- [x] **P7.2 — Supabase Cloud Database Schema, RLS & ES256 JWKS Auth**
  - *Deliverable:* Triển khai toàn bộ 16 bảng nghiệp vụ + bảng `alembic_version` (stamped `007_audit`) lên Supabase project `CareerOS_AI` (`ap-southeast-1`), bật Row Level Security (RLS) trên toàn bộ 17 bảng `public`, nâng cấp `backend/app/core/security.py` và `backend/pyproject.toml` (`pyjwt[crypto]`) hỗ trợ xác thực JWT **ES256 JWKS** của Supabase (kèm fallback HS256 cho dev/test).
  - *Verify:* Supabase Security Advisor trả về `0` lỗi bảo mật; đăng ký (`POST /api/v1/auth/register`) và đăng nhập (`POST /api/v1/auth/login`) tạo bản ghi thực tế trong bảng `public.users` + `public.user_profiles` thành công.

- [x] **P7.3 — Cloud `DATABASE_URL` Normalization, IPv4 Session Pooler & CORS-Safe DB Error Handling**
  - *Deliverable:* Chuẩn hóa `DATABASE_URL` cho `asyncpg` + TLS SSL trong `backend/app/core/database.py`, cấu hình Supabase IPv4 Session Pooler (tránh lỗi IPv6-only của direct host trên mạng local), escape ký tự `%` -> `%%` cho `ConfigParser` trong `backend/alembic/env.py`, và bổ sung handler `SQLAlchemyError`/`OSError` -> HTTP `503 DATABASE_UNAVAILABLE` (nằm trong CORS middleware) tại `backend/app/core/exceptions.py`.
  - *Verify:* `alembic current` hiển thị `007_audit (head)`; lỗi kết nối DB trả về JSON chuẩn kèm CORS header thay vì lỗi mạng trình duyệt không rõ nguyên nhân.

- [x] **P7.4 — Dev-Safe Storage Fallback (`R2StorageClient`), Rate Limiter & Resume Upload UX Fix**
  - *Deliverable:* Bổ sung fallback lưu tệp cục bộ `backend/.local_storage/` (gitignored, mount `/api/v1/local-assets` chỉ khi `APP_ENV=development`) trong `backend/app/core/storage.py` và `backend/app/main.py` khi chưa cấu hình Cloudflare R2; hỗ trợ Upstash Redis TLS và bỏ qua an toàn khi Redis offline ở dev trong `backend/app/core/rate_limit.py`; bọc `try/catch` cho `uploadMutation.mutateAsync` tại `frontend/src/features/resume/components/ResumeAnalyzerWorkspace.tsx` để loại bỏ cảnh báo unhandled rejection (`1 Issue`) trên Next.js dev overlay.
  - *Verify:* `ruff check .`, `pytest -q`, `npx tsc --noEmit`, `npm run lint` xanh 100%; tải lên CV PDF/DOCX tại `http://localhost:3000/resume` hoạt động mượt không cần R2 ở môi trường dev.

- [x] **P7.5 — AI Provider Keys, Gemini Model Upgrade & Dashboard Live Data Sync**
  - *Deliverable:* Nâng cấp `AIGatewayService` tự động fallback sang bất kỳ provider AI nào đã cấu hình key (`GEMINI_API_KEY` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`) kèm mã lỗi tường minh `AI_PROVIDER_NOT_CONFIGURED`; cập nhật `GEMINI_MODEL_PRIMARY=gemini-3.5-flash-lite`; nối đủ 5 query dữ liệu thật cho Dashboard (`CareerDashboard`, `DashboardKpiGrid`, `DashboardActivityPanels`) và tự động invalidate `subscription-status` sau mỗi lượt AI.
  - *Verify:* Live test Gemini trả JSON hợp lệ trong `1.83s`; Dashboard hiển thị đồng nhất ATS Score, AI Quota (`Đã dùng X/5`), Career Roadmap, Portfolio Status và Quick Start Checklist.

- [x] **P7.6 — Full Bilingual Support (Tiếng Việt / English) across UI, CV Analysis, Career Coach & Portfolio/PDF**
  - *Deliverable:* Xây dựng hệ thống i18n chuẩn TypeScript Strict đồng bộ SSR/CSR (`careeros_locale` cookie + `I18nProvider` + `LanguageSwitcher` trên Landing, Auth, Workspace, Public `/p/[slug]`); bổ sung `OutputLanguage (vi|en)` cho Backend (`resume/analyze`, `career/roadmap`, `career/skill-gap`, `portfolio/generate`, `pdf_qr.py`) và bộ chọn `OutputLanguageSelector` độc lập ngay trên form phân tích CV, Career Coach và tạo Portfolio Website + PDF A4.
  - *Verify:* `ruff check .`, `pytest -q`, `npx tsc --noEmit`, `npm run lint`, `npm run build` xanh 100%; chuyển đổi VI ↔ EN tức thì trên toàn bộ 15 routes và xuất được nội dung AI & PDF theo đúng ngôn ngữ đã chọn.

- [x] **P7.7 — Documentation Sync (`PRD`, `UI_UX_SPEC`, `ARCHITECTURE`, `UAT_AND_DR_RUNBOOK`, `PLAN`)**
  - *Deliverable:* Rà soát và đồng bộ 100% 5 tài liệu kỹ thuật trong `docs/` khớp hoàn toàn với mã nguồn hiện tại: song ngữ VI/EN (UI + CV/Career/Portfolio/PDF), Dashboard live data & quota sync, AI Gateway tertiary fallback (`gemini-3.5-flash-lite`), Supabase Cloud ES256 JWKS + RLS + IPv4 Session Pooler, `fpdf2` Unicode PDF, dev-only `.local_storage/` fallback và kết quả nghiệm thu `56/56 pytest` + `15/15` routes build.
  - *Verify:* Không còn sai lệch giữa tài liệu và mã nguồn thực tế (`git diff --stat docs/`).

- [x] **P7.8 — User Avatar Across App, CV Analyzer & Portfolio/PDF (`008_profile_avatar`)**
  - *Deliverable:* Tạo và áp dụng Alembic migration `008_profile_avatar` (`avatar_url`, `avatar_object_key` trên `user_profiles`) lên Supabase Cloud; triển khai xử lý ảnh an toàn `Pillow` (`avatar.py`: JPEG/PNG/WebP ≤ 5MB, cắt vuông `512×512`, xóa EXIF/GPS), endpoints `POST/DELETE /api/v1/users/profile/avatar`, `R2StorageClient.download_bytes()`, nhúng ảnh đại diện trực tiếp vào Header của **PDF Portfolio A4** (`pdf_qr.py`), component `UserAvatar` & `AvatarUploadCard` tích hợp xuyên suốt App Shell Topbar, Career Dashboard, User Profile, AI Resume Analyzer (`AtsScoreCard`), Portfolio Builder và Public `/p/[slug]`, đồng thời đồng bộ đầy đủ 5 tài liệu kỹ thuật trong `docs/`.
  - *Verify:* `alembic current` -> `008_profile_avatar (head)`, `ruff check .` (0 lỗi), `pytest -q` (`56/56 passed`), `tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.9 — 3-Level Standard Career Industry Taxonomy (`009_career_taxonomy`)**
  - *Deliverable:* Xây dựng đặc tả cây ngành nghề chuẩn 3 cấp độ (`docs/CAREER_TAXONOMY.md`: **4 Nhóm ngành lớn → 14 Ngành nghề → 59 Chuyên ngành cụ thể**, song ngữ VI/EN); tạo và áp dụng migration `009_career_taxonomy` (`industry_group_code`, `industry_sector_code`, `specialization_code` + partial index trên `user_profiles`) lên Supabase Cloud; triển khai `backend/app/modules/profile/taxonomy.py`, endpoint `GET /api/v1/users/career-taxonomy`, kiểm định phân cấp 3 cấp trong `PUT /api/v1/users/profile`, nạp `career_taxonomy_path` vào AI Gateway context (`Career Coach`, `Portfolio`), component `CareerTaxonomySelector.tsx` trên `/profile`, badge phân cấp trên Dashboard & Portfolio, và đồng bộ toàn bộ 5 tài liệu trong `docs/`.
  - *Verify:* `alembic current` -> `009_career_taxonomy (head)`, `ruff check .` (0 lỗi), `pytest -q` (`57/57 passed`), `tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.10 — AI Career Coach 3-Level Taxonomy Upgrade, Gemini 503 Resilience & Dev Quota Toggle**
  - *Deliverable:* Nâng cấp **AI Career Coach (`/career`)** tích hợp trực tiếp `CareerTaxonomySelector`, 12 gợi ý lộ trình chuyển đổi (`presets.ts`) phủ đủ **4 Nhóm ngành lớn** (tự lọc theo Cấp 1, song ngữ VI/EN), truyền `industry_group_code/industry_sector_code/specialization_code` qua `POST /api/v1/career/roadmap` & `/skill-gap`, mở rộng `ROLE_BENCHMARKS` cho đủ 4 Nhóm ngành lớn, hiển thị badge phân cấp trên Roadmap/Skill Gap; bổ sung tự động retry model dự phòng trong `GeminiProvider` khi gặp lỗi quá tải tạm thời `HTTP 503/429`; bổ sung cờ `AI_QUOTA_ENFORCED=false` (chỉ hiệu lực khi `APP_ENV=development`, UI hiện `Dev Unlimited`) và đồng bộ đầy đủ 5 tài liệu kỹ thuật (`PLAN.md`, `ARCHITECTURE.md`, `PRD.md`, `UAT_AND_DR_RUNBOOK.md`, `UI_UX_SPEC.md`).
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`60/60 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.11 — Independent VI & EN Portfolios with Zero Mixed-Language Guarantee (`010_portfolio_language`)**
  - *Deliverable:* Tạo và áp dụng migration `010_portfolio_language` (`portfolios.language` + `uq_portfolios_user_language (user_id, language) WHERE deleted_at IS NULL`) lên Supabase Cloud; tách độc lập hoàn toàn 2 phiên bản Portfolio Tiếng Việt (`vi`) và Tiếng Anh (`en`) với slug (`-vi` / `-en`), Website URL, PDF A4 và QR Code riêng; nâng cấp `PortfolioContentLLMOutput`, AI Prompt & `pdf_qr.py` dịch 100% toàn bộ Địa điểm (`localized_location`), Kinh nghiệm (`experiences`), Học vấn (`educations`) và Chứng chỉ (`certifications`) kèm luật **Zero Mixed-Language**; bổ sung `PortfolioVersionTabs` trên `/portfolio`, khóa cứng đơn ngữ trên `PortfolioRenderer` & `PublicPortfolioView` (`/p/[slug]` liên kết chéo `alternate_slugs` giữa 2 trang thật), hiển thị badge `VI`/`EN` trên Dashboard và đồng bộ đầy đủ 5 tài liệu kỹ thuật.
  - *Verify:* `alembic current` -> `010_portfolio_language (head)`, `ruff check .` (0 lỗi), `pytest -q` (`60/60 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.12 — Project-Wide 3-Level Career Taxonomy Unification (Auth, Verify, Profile, Resume & Landing)**
  - *Deliverable:* Đồng bộ **Cây ngành nghề chuẩn 3 cấp độ (`4 → 14 → 59`)** xuyên suốt toàn bộ hệ thống: thay dropdown 5 nhóm IT cũ trên `/register` bằng `CareerTaxonomySelector layout="stacked"` (bắt buộc Cấp 1), mở rộng `POST /api/v1/auth/register` & `POST /api/v1/auth/login` lưu/trả 3 mã taxonomy kèm tự suy diễn `user_class` tương thích ngược (`derive_legacy_user_class`), hiển thị badge ngành nghề trên `/verify-email` và thông điệp đa ngành ở `AuthSplitShell`; gỡ bỏ dropdown 5 nhóm IT trùng lặp trên `/profile` (`PersonalInfoTab`); nạp `career_taxonomy_path` vào AI Prompt đa ngành của `ResumeService` và hiển thị badge ngành trên `/resume`; nâng cấp Landing Page (`/`, `TargetRolesTabs`) sang 4 Nhóm ngành chuẩn (song ngữ VI/EN) và đồng bộ 5 tài liệu cốt lõi.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`61/61 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.13 — Zero-Hallucination ATS CV Generator from User Profile (PDF A4 + Word DOCX)**
  - *Deliverable:* Xây dựng động cơ chống ảo giác 3 lớp (`backend/app/modules/resume/cv_builder.py`) và endpoint `POST /api/v1/resume/generate-from-profile` (tái sử dụng bảng `resumes`, không cần migration DB): khóa cứng ngày tháng/liên hệ từ DB theo `source_index`, neo kỹ năng theo `source_index` để dịch chuẩn 100% đơn ngữ (`VI|EN`) mà vẫn chặn kỹ năng bịa đặt, tích hợp **Zero Mixed-Language Repair Gate** (`find_mixed_language_leaks` + tự dịch sửa rò rỉ ngôn ngữ), quét/lọc số liệu ảo, bỏ qua mục trống (`422 PROFILE_DATA_INSUFFICIENT` nếu hồ sơ rỗng), xuất đồng thời **PDF A4 1 cột căn lề trái (`fpdf2`)** và **Word `.docx` (`python-docx`)** chuẩn 8 tiêu chí ATS (ảnh đại diện mặc định TẮT); xây dựng `ProfileCvGeneratorPanel.tsx` & `AtsCvPreviewCard.tsx` trên `/resume` kèm nút tải PDF/DOCX và **Chấm điểm ATS ngay**; đồng bộ đầy đủ 5 tài liệu kỹ thuật.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`63/63 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.14 — UI/UX Quick Wins Across All Pages (100% VI System Labels, Badge No-Wrap CSS & Dashboard Portfolio Quick Share)**
  - *Deliverable:* Việt hóa 100% toàn bộ nhãn hệ thống khi ở chế độ `[VI]` xuyên suốt 8 từ điển (`common`, `dashboard`, `profile`, `resume`, `career`, `portfolio`, `billing`, `marketing`) và các component (`BillingWorkspace`, `CareerCoachWorkspace`, `RoadmapTimelineTab`, `DashboardKpiGrid`) — chỉ giữ thuật ngữ kỹ thuật quốc tế bắt buộc (`ATS`, `CV`, `PDF`, `DOCX`, `QR`, `AI`, `VNPay`, `MoMo`); thêm `whitespace-nowrap shrink-0` vào `Badge`, `DashboardActivityPanels` (`Q1 · T1..T12`) và `RoadmapTimelineTab` chống gãy dòng lệch hàng; bổ sung 2 nút **Sao chép link** (`Copy`) và **Tải QR** (mở `QrCodeDialog` trực tiếp) ngay trên thẻ **Trạng thái Portfolio** ở Dashboard; đồng bộ `UI_UX_SPEC.md` và `PLAN.md`.
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes) và xác minh live `http://localhost:3000/dashboard`.

- [x] **P7.15 — Dashboard Clarity, Bilingual Roadmap Actionability, CV-vs-JD Matching & Structured Billing/Quota Control**
  - *Deliverable:* (1) Dashboard: chuẩn hóa `/p/{slug}` không khoảng trắng thừa, giải thích & tooltip phân biệt `12/12` mốc lộ trình vs `Mức độ sẵn sàng %`, thay banner Portfolio trùng lặp ở cuối trang bằng gợi ý hành động tiếp theo thông minh (`JD Match` / phiên bản ngôn ngữ còn thiếu); (2) Đồng bộ dịch song ngữ VI/EN cho tiêu đề & sản phẩm đầu ra các mốc lộ trình (`roadmap-i18n.ts`); (3) Nút **Tạo nháp tài liệu** trên từng mốc ở Dashboard & `/career` nối `POST /api/v1/career/roadmap/{id}/draft-deliverable` + `DeliverableDraftModal` (sao chép & tải `.md`); (4) Tab **Chấm điểm CV theo JD** (`POST /api/v1/resume/match-jd` + `JobMatchPanel.tsx`) trả `%` độ phù hợp, từ khóa khớp/thiếu & gợi ý sửa từng đoạn không bịa kinh nghiệm; (5) Bật lại `AI_QUOTA_ENFORCED=true` trong `backend/.env`, mở rộng `billing_tier` (`job_hunt_pass` 49k/14 ngày & `monthly_premium` 99k/30 ngày kèm quyền lợi Portfolio nâng cao) + bảng minh bạch cơ chế kiểm soát lượt dùng AI trên `/billing`; đồng bộ đầy đủ 5 tài liệu cốt lõi.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`66/66 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).
- [x] **P7.16 (3-Tier Plan Operations, Exact 1:1 Billable AI Quota & Portfolio Pro Analytics):**
  - **Database Migration `011_tiers_portfolio_analytics`:** Thêm `subscriptions.billing_tier` (`free` | `job_hunt_pass` | `monthly_premium`), `ai_usage_logs.billable` (index `idx_ai_usage_user_month_billable`), và `portfolios.custom_domain`, `view_count`, `qr_scan_count`, `last_viewed_at` trên Supabase PostgreSQL.
  - **Cơ chế đếm lượt AI chính xác 1:1:** `AIGatewayService.execute(..., billable=bool)` tách biệt lượt tính phí và bước nội bộ (*CV Language Repair Gate* và *Skill Gap* cặp liền *Roadmap* mới trong 120s đặt `billable=False` — không trừ đúp 2 lượt); `count_monthly_ai_usage` chỉ đếm `status='succeeded' AND billable=true`; thêm `AIFeature.RESUME_JD_MATCH` & `DELIVERABLE_DRAFT` và trả `recent_ai_usage` ngay trong `GET /api/v1/subscription/status`.
  - **Phân quyền vận hành thật cho 3 gói & Dev Sandbox Checkout:** Phân biệt rõ `free` (5 lượt/tháng, 1 Portfolio), `job_hunt_pass` (49.000đ/14 ngày, AI không giới hạn, 1 Portfolio, cho phép nâng cấp lên `monthly_premium`), và `monthly_premium` (99.000đ/30 ngày, AI không giới hạn, 2 Portfolio VI & EN độc lập, `PATCH /api/v1/portfolio/{id}/custom-domain`, đếm thật `view_count` & `qr_scan_count` qua `?src=qr` trong `GET /portfolio/public/{slug}`); thêm `POST /api/v1/subscription/dev/complete-payment` (chặn `403` ngoài `development`) để kiểm thử chuyển gói ngay trên trình duyệt.
  - **Đồng bộ giao diện toàn dự án:** Landing Page (`PricingSection` 3 cột), `UpgradePaywallModal` (chọn 49k/99k + chế độ khóa tính năng Premium), `BillingWorkspace` (nhật ký tiêu hao AI thực tế 1:1 + badge gói đang dùng), `PaymentResultCard` (Dev Sandbox confirm), `DashboardKpiGrid` (badge 3 gói + lượt xem/QR), `PortfolioBuilderWorkspace` + `PortfolioProPanel` (khóa song ngữ, Custom Domain + DNS CNAME, Pro Analytics).
  - *Verify:* `alembic upgrade head -> 011_tiers_portfolio_analytics (head)`, `ruff check .` (0 lỗi), `pytest -q` (`68/68 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

---

## Phase 8: Growth v2.1 Enterprise-Ready Platform (Releases 2.0 – 2.5 theo `docs/07`–`docs/13`)
- [x] **P8.1 (Database Migration `012_growth_v21_platform` & 30-Table DDD Compliance):**
  - Tạo mới 14 bảng chuẩn DDD (`interview_sessions`, `interview_questions`, `interview_answers`, `salary_reports`, `skill_roi_items`, `cover_letters`, `linkedin_imports`, `career_health_scores`, `career_goals`, `analytics_events`, `learning_plans`, `learning_items`, `referral_accounts`, `referrals`) + bổ sung `subscriptions.bonus_ai_credits` & gói `professional` (`299.000 VNĐ/30 ngày`).
- [x] **P8.2 (Release 2.0 — AI Interview Coach | FR-101..105):**
  - Backend `backend/app/modules/interview/` (`POST/GET /interview/sessions`, `/answers`, `/complete`, tính đúng 1 lượt AI cho cả phiên); Frontend `/interview` hỗ trợ HR / Technical / Leadership / Voice (Web Speech API đọc câu hỏi & nhận giọng nói), Rubric 4 tiêu chí và Kế hoạch cải thiện.
- [x] **P8.3 (Release 2.1 — Salary Intelligence | FR-201..204):**
  - Backend `backend/app/modules/salary/` (`POST /salary/analyze`, `GET /salary/reports`); Frontend `/salary` hiển thị khung lương `Min/Median/P75/Max` VNĐ, Skill ROI, Promotion Forecast, Compensation Trends 2024–2028 và Kịch bản đàm phán.
- [x] **P8.4 (Release 2.2 — AI Cover Letter & Release 2.3 — LinkedIn Profile Import | FR-301..303):**
  - Backend `POST/GET /resume/cover-letter(s)` + Frontend tab thứ 4 **`Thư ứng tuyển AI`** trong `/resume` (Zero Hallucination, sao chép & tải `.md`).
  - Backend `backend/app/modules/linkedin/` (`POST /linkedin/import-text`, `/import-pdf`, `/sync/{id}`) + Frontend `LinkedInImportCard` ngay trên `/profile` (chuẩn hóa, hiển thị Diff và đồng bộ 1-click).
- [x] **P8.5 (Release 2.4 — Career Analytics | FR-401..404 & Learning Recommendation Engine):**
  - Backend `backend/app/modules/analytics/` (`GET /analytics/overview`, `POST/PATCH/DELETE /analytics/goals`, `POST /analytics/events`) tính Career Health Score (5 trụ cột), Career Success Score (4 trụ cột), North Star Metric (*Monthly Career Growth Sessions*) và Career Alerts; Frontend `/analytics`.
  - Backend `backend/app/modules/learning/` (`POST /learning/recommendations`, `GET /learning/plans`, `PATCH /learning/items/{id}`) gợi ý khóa học/chứng chỉ từ Microsoft Learn, Coursera, Udemy, AWS Skill Builder, Google Career Certificates; Frontend `/learning`.
- [x] **P8.6 (Release 2.5 — Referral Program & Professional Tier 299k):**
  - Backend `backend/app/modules/referral/` (`GET /referral/me`, `POST /referral/apply`) + tích hợp `?ref=` trên `/register` tự động thưởng `+7 ngày Premium` & `+5 lượt AI` cho người mời, `+3 lượt AI` cho người được mời; Frontend `/referral` & bổ sung gói **Professional (299.000 VNĐ/30 ngày)** trên `/billing`.
  - *Verify:* `alembic upgrade head -> 012_growth_v21_platform (head)`, `ruff check .` (0 lỗi), `pytest -q` (`72/72 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes).
- [x] **P8.7 (Chuẩn hóa Phân quyền & Giao diện 4 Gói Dịch vụ Không Mơ Hồ — Free / Săn việc 49k / Premium Tháng 99k / Professional 299k):**
  - **Backend Single-Source-of-Truth (`subscription/quota.py`, `subscription/schemas.py`):** Mở rộng `EntitlementsSummary` đủ 14 cờ quyền lợi rõ ràng và bổ sung helper `require_entitlement(...)` (HTTP `402` với mã `FEATURE_REQUIRES_PREMIUM` / `FEATURE_REQUIRES_PROFESSIONAL`). Thực thi nghiêm ngặt trên toàn bộ Growth API:
    + **Miễn phí (`0đ`):** 5 lượt AI/tháng (+ Referral), trải nghiệm lõi (CV ATS, JD Match, Cover Letter, Lộ trình 12T, Phỏng vấn HR/Tech văn bản), 1 Portfolio, xem trước Career Health Score & Referral.
    + **Săn việc Ngắn hạn (`49.000đ/14 ngày`):** AI không giới hạn 14 ngày cho toàn bộ luồng Săn việc lõi + 1 Portfolio (khóa Growth Premium+: 2 bản Portfolio, Custom Domain, LinkedIn Sync, Learning Engine, Salary Intelligence, Full Career Analytics).
    + **Premium Tháng (`99.000đ/30 ngày`):** Toàn bộ Săn việc 30 ngày + 2 bản Portfolio VI & EN + Custom Domain + Pro Analytics + LinkedIn Sync + Learning Engine + Salary Intelligence (`Junior → Lead`: Benchmark/Skill ROI/Trends) + Full Career Analytics (Health, Success, Alerts, Goals).
    + **Professional (`299.000đ/30 ngày`):** Toàn bộ Premium Tháng + Phỏng vấn Leadership & Voice + cấp bậc `Manager / Director` + Khung lương `Manager / Director` + Promotion Forecast + Negotiation Playbook + Xuất Báo cáo Executive Career Analytics (`.md`).
  - **Frontend UI & UX Đồng bộ 4 Gói:**
    + `DashboardShell.tsx`: Thẻ trạng thái gói đang dùng tại chân Sidebar + badge `Premium` / `Lite` trên menu Growth.
    + `UpgradePaywallModal.tsx` + `TierFeatureGateCard.tsx`: Hỗ trợ phân tầng `any` / `monthly_premium` / `professional` và hiển thị thẻ khóa quyền lợi nhất quán.
    + `PricingSection.tsx` (Landing Page 4 cột) & `BillingWorkspace.tsx` + `TierComparisonMatrix.tsx`: Bảng so sánh chi tiết 13 dòng quyền lợi × 4 gói + danh mục tiêu hao 1:1 bao phủ toàn bộ Growth v2.1.
    + Gắn nhãn/khóa đúng gói trên 5 trang Growth: `/interview` (Leadership/Voice/Manager -> Pro), `/salary` (Free/Job-Hunt -> Premium gate; Premium -> Pro gate cho Manager/Director, Promotion Forecast & Negotiation), `/profile` LinkedIn (Premium gate), `/learning` (Premium gate), `/analytics` (Preview Health Score cho Free/Job-Hunt; Full cho Premium; nút xuất Báo cáo Executive `.md` cho Professional).
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`75/75 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes).
- [x] **P8.8 (Automated Full-App Chrome E2E QA Audit, Bugfixes & QA Testing Skills Setup):**
  - **Cài đặt QA Skills chính chủ (`.agents/skills/`):** `webapp-testing` (`anthropics/skills@webapp-testing`) và `playwright-cli` (`microsoft/playwright-cli@playwright-cli`), kết hợp plugin `Chrome DevTools`.
  - **Backend Fixes:** Sửa lỗi Critical `500` tại `GET /api/v1/referral/me` (`settings.app_public_url` → `settings.public_web_url`); bảo mật Server-side cho `GET /api/v1/analytics/overview` (ẩn `success_score`, `success_breakdown`, `alerts`, `goals` khi `career_analytics_full=False` với cờ `analytics_full_locked=True`); bổ sung unit tests cho cả 2 endpoint.
  - **Frontend UI/UX, Consistency, i18n & WCAG Fixes:** Sửa tràn ngang desktop `/analytics` (`stacked` `TierFeatureGateCard`), tràn ngang mobile `/dashboard` (wrap taxonomy badge) và `/billing` (`overflow-hidden`); bổ sung trạng thái lỗi + nút Thử lại trong `ReferralWorkspace`; làm rõ nhãn Sidebar (`Còn 4/5 lượt AI` / `4/5 AI left`) khớp 100% KPI Dashboard; Việt hóa 100% H1/subtitle 5 trang Growth qua `LocalizedPageHeader` và gỡ mã dev nội bộ (`Growth v2.1`/`R2.3`); sửa 12 cảnh báo WCAG DevTools (`OutputLanguageSelector` `aria-labelledby`, `<Textarea>` `id`/`name` trên `/interview`); đồng bộ `<title>` đa ngành + `BƯỚC 01..04` trên Landing và prefill `target_role` Tab 1 `/resume`.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`78/78 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes), và re-verify trực tiếp trên Chrome (Desktop 1200px & Mobile 390px).
- [x] **P8.9 (Full 14-Route Bilingual VI/EN, Font/Typography, Mobile 390px & WCAG 2.1 AA Polish):**
  - **Mobile 390×844 (14/14 routes 0px tràn ngang):** Sửa tràn ngang badge ngành nghề trên `/profile` (`CareerTaxonomySelector.tsx`, `PersonalInfoTab.tsx`), nút submit `/portfolio`, badge chuyên mục `/interview`, và badge Hero trên Landing Page `/`.
  - **Song ngữ VI ↔ EN triệt để & đồng bộ `document.title`:** Sửa sót `"Premium Tháng+"` ở chế độ `[EN]` (`LinkedInImportCard.tsx`), Việt hóa placeholder tab Kinh nghiệm & Chứng chỉ (`VD: ...`), Việt hóa tùy chọn độ khó `/interview`, gỡ nhãn `"MVP 1.0"` ở Auth và đồng bộ `document.title` live theo nút `VI | EN` trên toàn bộ 14 trang.
  - **Font & WCAG 2.1 AA:** Xác minh `Plus Jakarta Sans` & `JetBrains Mono` tải đủ 100% dấu tiếng Việt; nâng tương phản `--color-text-muted` (`#94A3B8` → `#64748B`, `4.76:1`), chỉnh badge Sidebar sang `text-text-secondary` (`6.9:1`), và gắn đầy đủ `htmlFor`/`id`/`name` cho toàn bộ 45 ô nhập liệu trên `/profile` (`0` ô thiếu nhãn).
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes), Chrome re-verify 100% PASS.
- [x] **P8.10 (Quy trình 5 Bước Hồ sơ Sự nghiệp `/profile` + Sửa lỗi 500 LinkedIn Sync):**
  - **Backend Fixes:** Sửa lỗi `AttributeError` 500 tại `LinkedInService.sync_to_profile` (`ProfileService.upsert_profile` → `ProfileService.update_full_profile`); chuẩn hóa trọng số `calculate_completeness_score()` 5 bước (`30% / 25% / 15% / 20% / 10%`, cộng `+5%` cho `industry_group_code` không tụt điểm từ `15%` khởi tạo); bổ sung unit tests (`80/80 passed`).
  - **Frontend 5-Step Profile Wizard (`ProfileStepperNav`, `ProfileStepFooter`, `useProfileWizard`):**
    + Hỗ trợ 2 chế độ tự động: **Guided Onboarding Mode** (khóa tuần tự khi tài khoản mới chưa xong Bước 1) và **Free-Edit Mode** (mở tự do cả 5 bước khi đã có dữ liệu Bước 2–5), kèm thanh trọng số `%` từng bước và nút nhảy nhanh tới mục còn thiếu (`+20% để đạt 100%`).
    + Chống mất dữ liệu bằng cờ `isDirty` (upload Avatar / refetch không ghi đè form), tự động lưu/khôi phục bản nháp `localStorage`, validate theo phạm vi bước hiện tại song ngữ VI/EN (khớp `expiry_date >= issue_date` & max length Backend), và invalidate `["analytics-overview"]` ngay sau khi lưu.
    + Nâng cấp `SkillsTab` (bổ sung `category`, chip gợi ý kỹ năng nhanh **0 lượt AI** theo 4 Nhóm ngành lớn, cảnh báo nhẹ BR-03 khi đổi ngành nghề ở Bước 1) và `LinkedInImportCard` dạng Collapsible Quick-Start Banner gọn gàng.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`80/80 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes), Chrome E2E verify Desktop & Mobile 390px.

- [x] **P8.11 (Siết khóa tuần tự 5 bước `/profile` — chống nhảy bước & mất dữ liệu):**
  - **Khóa tuần tự chặt (BR-01/BR-02):** Tài khoản mới chỉ mở Bước `N+1` sau khi Bước `N` được *Lưu & Tiếp tục* hoặc *Bỏ qua* (Bước 1 bắt buộc: `Họ và tên` ≥ 2 ký tự + `Nhóm ngành Cấp 1` + `Vị trí mục tiêu`). Free-Edit Mode chỉ mở khi đã có nền tảng + dữ liệu Bước 2–5, hoặc đã *Hoàn tất* Bước 5 (ghi nhớ bằng `careeros_profile_onboarded_v1`). Đã loại bỏ lỗ hổng cũ: chỉ cần lưu Bước 1 là mở cả 5 bước.
  - **Bước bị khóa vẫn bấm được nhưng hiển thị lý do** (`lockedReason`) thay vì `disabled` im lặng.
  - **Chặn mất dữ liệu khi chuyển bước:** so sánh dữ liệu bước hiện tại với `serverSnapshot` (`isCurrentStepDirty`); nếu có thay đổi chưa lưu khi bấm Stepper / `Quay lại` / `Bỏ qua` → hộp xác nhận 3 lựa chọn: *Lưu & Chuyển bước* / *Bỏ thay đổi & Chuyển* / *Ở lại*.
  - **Trạng thái Stepper 5 loại:** `Hoàn thành` / `Đang thực hiện` / `Đã bỏ qua` / `Bị khóa` / `Chưa điền` + nhãn `Có thay đổi chưa lưu`; điểm từng bước tính từ dữ liệu đã lưu nên tổng luôn khớp thanh `%` đầu trang.
  - **Tiêu đề bước hiện tại:** `Bước X / 5 · Tên bước · Bắt buộc/Tùy chọn` + hướng dẫn ngắn song ngữ VI/EN.
  - **BR-03:** Đổi `Nhóm ngành` hoặc `Vị trí mục tiêu` ở Bước 1 → luôn bật nhắc rà soát Bước 4 (giữ nguyên dữ liệu các bước sau).
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), Chrome Desktop & Mobile 390px VI/EN.

- [x] **P8.12 (Quy trình 4 Bước Tạo & Phân tích CV `/resume` thân thiện người mới + Context Carry-over):**
  - **2 lối vào nhanh & Stepper 4 bước (`ResumeStepperHeader`):** Mặc định mở **Bước 1: Tạo CV chuẩn ATS từ Hồ sơ** cho người mới kèm 2 thẻ lối vào rõ ràng (*Chưa có CV? Bắt đầu ở Bước 1* / *Đã có file CV? Đi tới Bước 2*), nối tiếp 4 bước `1. Tạo CV` → `2. Tải lên & Chấm ATS` → `3. Chấm theo JD (Tùy chọn)` → `4. Thư ứng tuyển AI & Lịch sử CV`.
  - **Context Carry-over xuyên suốt 4 bước:** Nâng trạng thái `selectedResumeId`, `targetRole`, `outputLanguage`, `jdText`, `companyName`, `generatedCv`, `activeAnalysis`, `jdMatchResult` lên `ResumeAnalyzerWorkspace` — tự động mang ngữ cảnh qua các bước, không mất dữ liệu khi chuyển bước hoặc đổi ngôn ngữ `VI / EN` trên header.
  - **Điều hướng thông minh & Chặn nhảy bước thiếu CV:** Bước 1 có tóm tắt danh tính Hồ sơ + nút cập nhật `/profile` nếu thiếu dữ kiện + CTA `Tiếp tục sang Bước 2: Chấm điểm ATS với CV này →`; Bước 2 cho tải file hoặc chọn nhanh CV từ Lịch sử + CTA sang Bước 3 / Bước 4 sau chấm ATS; Bước 3 hiện hướng dẫn 1 chạm quay về Bước 1/2 nếu chưa có CV + CTA mang JD sang Bước 4; Bước 4 hiện thanh ngữ cảnh đã kế thừa và `Lịch sử CV` có đủ 4 nút thao tác (`Xem lại`, `Phân tích`, `Chấm JD`, `Viết thư`).
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi).

- [x] **P8.13 (Lưu trữ DB Lịch sử Chấm JD & Đồng bộ đoạn viết lại vào Hồ sơ cá nhân):**
  - **Database Migration `013_resume_jd_matches` (Supabase head, 32 tables):** Thêm 2 bảng `resume_jd_matches` (lưu `match_score`, `summary`, `matched_keywords`, `missing_keywords`, `job_title`, `job_description`, `language`, `model_used`, `latency_ms`) và `resume_jd_suggestions` (lưu từng gợi ý sửa đoạn kèm `target_profile_section`, `target_item_id`, `target_label`, `sync_status`, `sync_mode`, `synced_at`).
  - **Backend API & Deterministic Target Resolution (0 AI cost):**
    + `POST /api/v1/resume/match-jd` tự động lưu kết quả vào DB và ánh xạ deterministic tới `Kinh nghiệm làm việc` (so khớp chuỗi con / token overlap ≥ 60%) hoặc `Tóm tắt chuyên môn`.
    + Thêm `GET /api/v1/resume/{resume_id}/jd-matches`, `GET /api/v1/resume/jd-matches/{match_id}`, và `POST /api/v1/resume/jd-matches/{match_id}/suggestions/{suggestion_id}/sync` (hỗ trợ chế độ `replace` thay đúng đoạn tại chỗ hoặc `append` nối cuối an toàn, kiểm tra giới hạn độ dài `bio ≤ 3000` / `description ≤ 4000`, ghi `audit_logs`, 0 lượt AI).
  - **Frontend UI (`JobMatchPanel`, `JdSyncDialog`):** Thanh chọn *Lịch sử chấm JD đã lưu* theo CV (tự tải lần gần nhất, không mất khi reload / đổi ngôn ngữ), hiển thị badge đích Hồ sơ & trạng thái `Đã đồng bộ`, giữ nguyên `Sao chép đoạn sửa` và thêm nút `Đồng bộ vào Hồ sơ` mở modal chọn đích + chế độ Thay thế/Bổ sung + xem trước Trước → Sau trước khi lưu.
  - *Verify:* `alembic upgrade head` (`013_resume_jd_matches`), `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`84/84 passed`), `npx tsc --noEmit` + `npm run lint` + `npm run build`.
