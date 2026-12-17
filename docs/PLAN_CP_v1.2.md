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


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## Phase 9: Enterprise Control Panel & Commercial Operations (CR-CP-001)
**Không xây lại Phase 1–8.** Trước mỗi Story, đối chiếu code và DB hiện hữu; trạng thái “đã triển khai” trong tài liệu không thay cho kiểm thử thực tế.
| Sprint | Hạng mục | Owner | Phụ thuộc | Trạng thái | Điều kiện hoàn thành |
|---|---|---|---|---|---|
| P9.1 | Kiểm kê code/schema/router, snapshot backup | Architect+Dev | v1 baseline | `[x]` Done | `GAP_REPORT.md`, `IMPLEMENTATION_BACKLOG.md`, `ARCHITECTURE_DECISIONS.md` + baseline `84/84` pass |
| P9.2 | RBAC permissions/scope/MFA | Dev | P9.1 | `[x]` Done | Migration `014_control_panel_rbac_config`, 6 roles / 21 permissions, `CP-T01`/`CP-T02` pass |
| P9.3 | Admin shell và audit | Dev | P9.2 | `[x]` Done | `/admin` (5 trang VI/EN, WCAG 2.1 AA, 403 guard) + `admin_audit_events` append-only redacted |
| P9.4 | Config/feature flags versioning | Dev | P9.3 | `[x]` Done | 7 default flags (`vietcombank=true`, cổng khác `false`), `config_versions`, rollback `CP-T14` pass |
| P9.5 | Plan Catalog/approval | Dev | P9.2 | `[x]` Done | Migration `015_plan_entitlements_catalog`, 4 gói `v1` chuẩn giá, 4-eyes approval (`CP-T04`/`CP-T05`/`CP-T06`) + Wizard 5 bước `/admin/plans` |
| P9.6 | Entitlement/quota ledger | Dev | P9.5 | `[x]` Done | `quota_reservations` + `SELECT ... FOR UPDATE` + `idempotency_key` (`CP-T07` pass: retry không trừ trùng) |
| P9.7 | Payment Adapter VNPay/MoMo | Dev | P9.5 | `[x]` Done | `PaymentGatewayAdapter` chuẩn hóa 5 cổng, feature flags `vnpay/momo/zalopay/viettel_money=false` (`CR-CP-002 (c)`) |
| P9.8 | Bank transfer + reconciliation | Dev | P9.7 | `[x]` Done | Migration `016_vietcombank_payments`, Vietcombank P0 secret-only (`VCB_*`), đối soát 2 bước + idempotent (`CR-CP-002 (a),(b)`) + `/admin/reconciliations` |
| P9.9 | ZaloPay/Viettel Money adapters | Dev | P9.7 | `[x]` Done | Khung `ZaloPayAdapter` & `ViettelMoneyAdapter` tắt mặc định, chặn checkout `403 GATEWAY_DISABLED` đến khi có duyệt Production |
| P9.10 | AI Ops + master data | Dev | P9.4 | `[x]` Done | Migration `018_taxonomy_master_data` (51 bảng, seed 77 node), CRUD `/api/v1/admin/taxonomy/*`, UI `/admin/taxonomy` + `CareerTaxonomySelector` tìm nhanh 1 chạm (`116/116 pytest`, `28/28 routes`) |
| P9.11 | Security/performance/DR/UAT | QA+Architect | P9.1–10 | `[x]` Done | `110/110 pytest`, `ruff 0`, `alembic check` sạch (`017`), `tsc/lint 0`, `next build 27/27`, 0 Critical/High |
| P9.12 | Canary release & handover | Dev+QA+PO | P9.11 | `[x]` Ready | Xuất `docs/RELEASE_READINESS_v1.2.md` & quy trình Rollback — chờ ký duyệt Go-Live Production |

### Thứ tự ưu tiên thực tế
CP-1: P9.1–4 (6–8 tuần); CP-2: P9.5–8 (6–8 tuần); CP-3: P9.9–12 (4–6 tuần, phụ thuộc khả năng đối tác). Không cam kết tất cả trong một sprint.
### Antigravity workflow
Mỗi task: đọc baseline → liệt kê file sẽ sửa → xác định migration/API/test → triển khai một lát cắt → chạy lint/test/build → báo diff và bằng chứng → chờ review. Không tự sửa các tài liệu baseline cũ.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.

---
## Nhật ký Tiến độ Thực thi `v1.2-CP` (Đã kiểm chứng thực tế)
- [x] **Phase 0 — System Discovery (`P9.1` | 2026-12-14):** Đọc đủ 8 tài liệu `*_CP_v1.2.md`, kiểm kê 10 hạng mục hệ thống live (`013_resume_jd_matches`, 32 bảng, 12 routers, 20 routes), chạy baseline (`84/84 pytest`, `ruff 0`, `tsc/lint 0`) và xuất bản `docs/GAP_REPORT.md`, `docs/IMPLEMENTATION_BACKLOG.md`, `docs/ARCHITECTURE_DECISIONS.md`.
- [x] **Phase 1 — Enterprise Control Panel (`P9.2` – `P9.4` | 2026-12-14):**
  - **Database Migration `014_control_panel_rbac_config (head)` (40 bảng):** Thêm 8 bảng additive (`roles`, `permissions`, `role_permissions`, `role_assignments`, `admin_audit_events`, `feature_flags`, `config_versions`, `approval_requests`); seed 6 vai trò RBAC, 21 mã quyền, và 7 feature flags mặc định (`payment.gateway.vietcombank=true`, các cổng khác `false`) qua `python -m app.modules.admin.bootstrap_admin`.
  - **Backend `/api/v1/admin/*`:** `require_permission` (deny-by-default), chặn tự nâng quyền & cấp `super_admin` trái phép, Dashboard 8 KPI (chỉ tính doanh thu `succeeded`), Feature Flags + rollback không cần deploy, Dynamic Config versioning + rollback, Append-only Audit Logs tự động che dữ liệu nhạy cảm.
  - **Frontend `/admin` (5 trang song ngữ VI/EN):** `/admin`, `/admin/flags`, `/admin/configs`, `/admin/users`, `/admin/audit`, bảo vệ route trong `middleware.ts`, màn hình `403 Forbidden` cho tài khoản không có vai trò quản trị.
  - *Verify:* `alembic current -> 014_control_panel_rbac_config (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`91/91 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`25/25` routes).
- [x] **Phase 2 — Plan Catalog & Centralized Entitlement Engine (`P9.5` – `P9.6` | 2026-12-14):**
  - **Database Migration `015_plan_entitlements_catalog (head)` (43 bảng):** Thêm 3 bảng additive (`plan_versions`, `plan_entitlements`, `quota_reservations`); seed đủ 4 gói `v1 (published)` đúng giá đã duyệt (`free` 0đ, `job_hunt_pass` 49.000đ/14 ngày, `monthly_premium` 99.000đ/30 ngày, `professional` 299.000đ/30 ngày) qua `python -m app.modules.admin.bootstrap_admin`.
  - **Backend `/api/v1/catalog/plans` & `/api/v1/admin/plans/*`:** Quản lý vòng đời `draft → pending_approval → published → archived`; chặn sửa trực tiếp phiên bản không còn `draft` (`409 PLAN_VERSION_IMMUTABLE`), bắt buộc 4-eyes maker ≠ checker (`403 SELF_APPROVAL_FORBIDDEN`), không đổi giá thuê bao cũ; `quota_ledger.py` dùng `SELECT ... FOR UPDATE` + `quota_reservations(idempotency_key)` đảm bảo retry không trừ trùng quota (`CP-T07`).
  - **Frontend `/admin/plans` (song ngữ VI/EN):** Danh sách phiên bản gói theo trạng thái + nút thao tác vòng đời (`Gửi duyệt`, `Phê duyệt`, `Xuất bản`, `Lưu trữ`) + Wizard 5 bước tạo gói nháp có autosave `localStorage` và màn hình xem trước trực tiếp Pricing card.
  - *Verify:* `alembic current -> 015_plan_entitlements_catalog (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`96/96 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`26/26` routes).
- [x] **Phase 3 — Vietcombank Payment (P0) & Reconciliation (`P9.7` – `P9.9` | 2026-12-14):**
  - **Database Migration `016_vietcombank_payments (head)` (47 bảng):** Thêm 4 bảng additive (`orders`, `payment_attempts`, `payment_webhook_inbox`, `reconciliation_items`), giữ nguyên 100% bảng `payments` lịch sử.
  - **Backend `/api/v1/billing/*` & `/api/v1/admin/payment-reconciliations/*`:**
    + `VietcombankTransferAdapter` đọc cấu hình hoàn toàn từ secret `VCB_*` (không hardcode STK), tự sinh mã tham chiếu duy nhất `COS...` và VietQR URL khi cấu hình đủ.
    + Chuẩn hóa `PaymentGatewayAdapter` cho `vietcombank`, `vnpay`, `momo`, `zalopay`, `viettel_money`; cổng ngoài Vietcombank mặc định tắt (`403 GATEWAY_DISABLED`, ẩn khỏi checkout — `CR-CP-002 (c)`).
    + Quy trình đối soát 2 bước (`verify` → `approve`): sai tiền/sai mã tham chiếu đánh dấu `mismatch` và chặn kích hoạt (`CR-CP-002 (a)`); duyệt lặp trên đơn đã `paid` là idempotent không cộng trùng hạn gói (`CR-CP-002 (b)`); hỗ trợ `reject` & `refund` có audit đầy đủ.
  - **Frontend `/billing` & `/admin/reconciliations` (song ngữ VI/EN):**
    + `/billing` (`VietcombankCheckoutCard`): chỉ hiển thị phương thức đang bật (`Vietcombank P0`), tạo đơn, sao chép STK/Số tiền/Nội dung `COS...`, hiển thị VietQR hoặc cảnh báo chờ secret `VCB_*`, nút *Kiểm tra trạng thái*.
    + `/admin/reconciliations` (`AdminReconciliationsView`): lọc theo trạng thái, nhập sao kê đối chiếu Bước 1, Duyệt & Kích hoạt Bước 2, Từ chối, Hoàn tiền có kiểm toán.
  - *Verify:* `alembic current -> 016_vietcombank_payments (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`102/102 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`27/27` routes).
- [x] **Phase 4 — Bilingual Content Engine (`vi → en` Async + Versioning | 2026-12-14):**
  - **Database Migration `017_bilingual_content_engine (head)` (49 bảng):** Thêm 2 bảng additive (`localized_content`, `translation_jobs`) và 2 cột trên `user_profiles` (`preferred_locale`, `bilingual_auto_translate_consent`).
  - **Backend `/api/v1/i18n/*` & Celery Worker (`backend/app/modules/i18n/`):**
    + `BilingualContentService`: lưu bản gốc tiếng Việt ngay trong transaction (`source_version` tự tăng), đánh dấu bản EN cũ `stale` (`CR-CP-002 (d)`), tạo `translation_job` bất đồng bộ (chạy qua `translate_content_job_task` Celery với retry & backoff).
    + `TranslationValidator`: bắt buộc bảo toàn 100% UUID, email, URL, số tiền/phần trăm, mã chứng chỉ/ngành (`AZ-104`, `ISO-27001`), mã giao dịch (`ORD-...`, `COS...`), tên riêng (`CR-CP-002 (f)`) và chặn rò rỉ dấu tiếng Việt trong bản EN (`CR-CP-002 (e)`).
    + Bảo vệ dữ liệu nhạy cảm: nội dung nhạy cảm (`is_sensitive=true`) chưa có `bilingual_auto_translate_consent=true` không gửi ra AI (`needs_review` + `CONSENT_REQUIRED`). Lỗi dịch/timeout tăng `attempts`, ghi `audit_logs` và tuyệt đối không mất bản gốc tiếng Việt (`CR-CP-002 (g)`).
  - *Verify:* `alembic current -> 017_bilingual_content_engine (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`107/107 passed`).
- [x] **Phase 5 — VI/EN User Interface & Locale Persistence (`CP-5.1` – `CP-5.2` | 2026-12-14):**
  - **Đồng bộ `preferred_locale` xuống PostgreSQL không mất state (`context.tsx`):** Khi chuyển `VI ↔ EN` qua `LanguageSwitcher`, cập nhật ngay React state + Cookie + `localStorage` + `document.documentElement.lang` (không reload trang nên giữ nguyên 100% form data, wizard progress, selected plan, payment state), đồng thời đồng bộ nền xuống `PATCH /api/v1/i18n/preferences` khi người dùng đã đăng nhập; cung cấp sẵn `bilingualConsent` & `setBilingualConsent`.
  - **Hiển thị nội dung động không trộn ngôn ngữ (`BilingualContentDisplay.tsx`) & chuẩn hóa từ điển Admin (`admin.ts`):** Ở chế độ `en`, chỉ hiển thị bản dịch đã `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng hoặc `stale`, hiển thị badge trạng thái chuẩn bằng tiếng Anh (`English translation in progress`) + hỗ trợ chỉnh sửa/duyệt EN tại chỗ (`PUT /api/v1/i18n/content/.../en`), tuyệt đối không trộn câu tiếng Việt; gom từ điển `reconciliations` của `/admin/reconciliations` vào `admin.ts`.
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi, 0 cảnh báo), `npm run build` (`27/27` routes).
- [x] **P9.10 — Master Data Career Taxonomy CRUD & UI/UX Optimization (2026-12-14):**
  - **Migration `018_taxonomy_master_data (head)` (51 bảng):** Thêm `taxonomy_nodes` & `taxonomy_aliases`; seed đủ 77 node gốc (`4 L1 / 14 L2 / 59 L3`) qua `bootstrap_admin.py`.
  - **Backend `/api/v1/admin/taxonomy/*` & Dynamic `/api/v1/users/career-taxonomy`:** Đầy đủ CRUD an toàn (`master_data:read` / `master_data:write`), đếm `profile_usage_count`, khóa bất biến `code`, chặn xóa khi còn nhánh con (`409 TAXONOMY_HAS_CHILDREN`) hoặc đang có hồ sơ tham chiếu (`409 TAXONOMY_IN_USE`), hỗ trợ quản lý alias và ghi `admin_audit_events`.
  - **Frontend `/admin/taxonomy` & `CareerTaxonomySelector.tsx`:** Bố cục Master-Detail 2 cột CRUD cây 3 cấp trong Control Panel; nâng cấp bộ chọn ngành ứng dụng đọc động từ API (`useCareerTaxonomyQuery`) kèm **ô tìm nhanh chuyên ngành 1 chạm (VI / EN / Alias)** và xử lý mượt mã lưu trữ.
  - *Verify:* `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`116/116 passed`), `npx tsc --noEmit` + `npm run lint` (0 lỗi), `npm run build` (`28/28` routes).
- [x] **Phase 6 — Full Regression/Security QA (`CP-T01..CP-T16` + `CR-CP-002 (a)-(g)`) & Controlled Release (`P9.11` – `P9.12` | 2026-12-14):**
  - Bổ sung `backend/tests/unit/test_phase6_security_regression.py` (chống IDOR trên đơn hàng, kiểm định che dữ liệu nhạy cảm `account_number`/`secret`/`api_key` trong `admin_audit_events`, kiểm định OpenAPI schema toàn hệ thống tương thích ngược `/api/v1` + v1.2).
  - Chạy nghiệm thu toàn diện: `alembic current -> 017_bilingual_content_engine (head)` (**49 bảng**), `alembic check` sạch, `ruff check .` (**0 lỗi**), `pytest -q` (**110/110 passed**), `npx tsc --noEmit` (**0 lỗi**), `npm run lint` (**0 lỗi**), `npm run build` (**27/27 routes**).
  - Xuất bản hồ sơ nghiệm thu Controlled Release tại `docs/RELEASE_READINESS_v1.2.md` kèm Pre-Go-Live Gate và Rollback Playbook (không tự deploy Production).


---

## Cập nhật Tiến độ Enterprise Phase 10 (`P10.1` – `P10.10` — 2026-12-15, Commit `cdbec33`)

- [x] **P10.1 — Baseline Reconciliation & Read-Only Audit:** Hoàn tất 11 báo cáo kiểm toán & hợp nhất tại `docs/phase10/P10.1_FULL_AUDIT_REPORT.md` (PO đã phê duyệt).
- [x] **Group A — Security Hardening (`A1`–`A5`):** Maker-Checker `FOR UPDATE`, Step-Up MFA `aal2`, Production JWT `iss`/`aud` & `preflight_prod.py`, Dynamic Rate Limiting, Dev Payment Endpoint Guard (`11/11` security tests PASS).
- [x] **Group B — Production Readiness (`B1`, `B2`, `B4` DONE; `B3` Script Ready / Pending Staging):** Alembic head `018_taxonomy_master_data` sạch, Prometheus metrics & 6 alert rules, `GET /api/v1/health/dependencies`, kịch bản DR cách ly `infra/scripts/rehearse_dr_isolated.sh`.
- [x] **Group C — Vietcombank Payment Acceptance (`C1`–`C3` DONE; `C4` Pending Finance Real-Money):** Nhập sao kê CSV + UI, 8/8 kịch bản thanh toán kiểm soát PASS.
- [x] **Group D — Bilingual Acceptance (`D1`–`D4` DONE Local):** Hook Profile VI → `BilingualContentService`, API retry job, `BilingualConsentCard` + audit log, Playwright E2E local **3/3 PASS (2.9s)**.
- [x] **Group E — AI FinOps (`E1`–`E3` DONE):** Hợp nhất `quota_ledger.py` vào `require_ai_quota`, Dashboard `/admin/ai-ops`, cảnh báo `20%` / `25%` doanh thu (`auto_action_disabled=True`).
- [x] **Group F — Revenue Analytics (DONE):** Dashboard `/admin/revenue` (Cash Collected, Recognized Revenue, MRR loại trừ gói 14 ngày, Refunds, Conversion, Churn) & Finance CSV Export múi giờ `Asia/Ho_Chi_Minh`.
- [x] **Group G — Organization Foundation Design (DONE — Design Only):** `docs/phase10/P10_ORG_FOUNDATION.md` (8 thực thể, ERD, Tenant Isolation, Candidate Data Sovereignty).
- [x] **P10.10 — Final Architecture Review & Release Gate (DONE):** Xuất `P10_FINAL_ARCHITECTURE_REVIEW.md`, `P10_RELEASE_READINESS_REPORT.md`, `P10_GO_NO_GO.md`.
- **Bằng chứng kiểm thử tổng hợp tại commit `cdbec33`:** Backend **139/139 pytest PASS**, `ruff check` 0 lỗi; Frontend `tsc`/`lint` 0 lỗi, `npm run build` **31/31 trang**; Playwright local E2E **3/3 PASS**.
- **Trạng thái Release Gate:** **GO FOR STAGING (`v1.2.0-rc1`)** · **CONDITIONAL NO-GO FOR PRODUCTION** cho đến khi hoàn tất diễn tập DR (`B3`) trên Staging/VPS và nghiệm thu tiền thật Vietcombank + ký duyệt Finance (`C4`).
