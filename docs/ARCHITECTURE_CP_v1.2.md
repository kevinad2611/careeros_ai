# CareerOS AI — System Architecture, API Contracts & Database Design

- **Phiên bản:** MVP 1.0 — Rev 1.1 (Đồng bộ thực tế sau Phase 7: Supabase Cloud ES256/RLS, Gemini 3.5 Flash Lite, Dev Storage Fallback & Song ngữ VI/EN; căn cứ [02_SAD_CareerOS_AI_v1.1_Full.md](./02_SAD_CareerOS_AI_v1.1_Full.md), [03_OpenAPI_CareerOS_AI_v1.0.md](./03_OpenAPI_CareerOS_AI_v1.0.md), [04_DDD_CareerOS_AI_v1.0.md](./04_DDD_CareerOS_AI_v1.0.md), [06_Deployment_Runbook_v1.0.md](./06_Deployment_Runbook_v1.0.md))
- **Kiến trúc chủ đạo:** **Modular Monolith** · **API First (REST)** · **Security By Design** · **AI Provider Agnostic (AI Gateway)**

---

## 1. Tổng quan Kiến trúc Hệ thống

```mermaid
flowchart TB
    User[Web Browser - Desktop / Mobile] --> CDN[Cloudflare CDN & WAF - TLS 1.3]
    CDN --> FE[Next.js 15 App Router - TypeScript / Shadcn]
    FE -->|REST API HTTPS /api/v1| API[FastAPI Modular Monolith]

    subgraph Backend_Core[FastAPI Modular Monolith - Hetzner VPS]
        API --> AuthMod[auth]
        API --> ProfMod[profile]
        API --> ResMod[resume]
        API --> CarMod[career]
        API --> PortMod[portfolio]
        API --> SubMod[subscription]
        ResMod & CarMod & PortMod --> AIGW[AI Gateway]
    end

    AuthMod --> Supa[Supabase Auth - JWT & Refresh]
    API --> PG[(PostgreSQL 16 - 16 Tables)]
    API --> Redis[(Redis - Cache / Rate Limit / Broker)]
    Redis --> Celery[Celery Workers - PDF / QR / Retry]
    Celery --> PG
    API & Celery --> R2[(Cloudflare R2 - CV / PDF / QR)]
    CarMod & ResMod --> Qdrant[(Qdrant Vector DB - BGE-M3)]

    subgraph AI_Gateway_Pipeline[AI Gateway]
        AIGW --> PB[Prompt Builder - 6 Parts]
        PB --> MR[Model Router + Fallback]
        MR --> P1[GPT-5]
        MR --> P2[Claude]
        MR --> P3[Gemini]
        MR --> P4[Ollama]
        P1 & P2 & P3 & P4 --> OV[Pydantic Output Validator]
    end

    SubMod <--> Pay[VNPay & MoMo Gateways]
    API & FE & Celery --> Obs[Sentry + Prometheus + Grafana]
```

### 1.1 Tech Stack cố định (Immutable Stack)
| Tầng hệ thống | Công nghệ bắt buộc | Mục đích cụ thể |
| :--- | :--- | :--- |
| **Frontend** | Next.js 15 (App Router), TypeScript (Strict), Tailwind CSS, Shadcn/UI, Lucide Icons, Zod, TanStack Query, Custom Typed i18n (`VI | EN`) | SPA/SSR Web App song ngữ VI/EN, Public Portfolio `/p/[slug]`, form validation |
| **Backend** | FastAPI (Python 3.12+), Pydantic v2, SQLAlchemy 2.0 (Async), Alembic, Celery, Redis, `fpdf2` + `qrcode` | Modular Monolith REST API, sinh PDF A4 Unicode song ngữ VI/EN & QR Code, async jobs |
| **Primary Database** | PostgreSQL 16 (`asyncpg` + TLS SSL, UUID PK, JSONB, TIMESTAMPTZ UTC) | Lưu trữ quan hệ & bán cấu trúc cho 16 bảng chuẩn DDD v1.0 (Docker local hoặc Supabase Cloud IPv4 Session Pooler + RLS) |
| **Vector Search** | Qdrant + Embedding Model **BGE-M3** (1024-dim, Cosine) | Đối sánh ngữ nghĩa kỹ năng CV vs Target Role Benchmarks cho Skill Gap |
| **Object Storage** | Cloudflare R2 (S3-compatible API + Bucket Versioning) + Dev local fallback (`.local_storage/`) | Lưu CV PDF/DOCX, PDF Portfolio, QR Code PNG, DB backup mã hóa |
| **Authentication** | Supabase Auth (**ES256 JWKS** + HS256 fallback, Refresh Token, Email Verification) | Quản lý danh tính, mã hóa mật khẩu, xác thực email, đặt lại mật khẩu |
| **AI Providers** | OpenAI (`gpt-5`), Anthropic (`claude-sonnet-4-20250514`), Google (`gemini-3.5-flash-lite`), Local (`llama3.2:3b` via Ollama) | Thực thi các tác vụ AI chuyên biệt qua AI Gateway |
| **Monitoring** | Sentry (Error Tracking), Prometheus (Metrics), Grafana (Dashboards/Alerts) | Giám sát latency, error rate < 1%, AI cost/token, uptime ≥ 99% |
| **Infrastructure** | Docker Compose (DEV), Hetzner VPS + Cloudflare CDN (UAT/PROD), GitHub Actions | Triển khai gọn nhẹ, chi phí tối ưu, CI/CD tự động |

---

## 2. Kiến trúc AI Gateway (AI Provider Agnostic)

Mọi lời gọi LLM trong toàn bộ hệ thống **bắt buộc** đi qua module `backend/app/modules/ai_gateway/`. Không bất kỳ module nghiệp vụ nào được gọi trực tiếp SDK của OpenAI/Anthropic/Google/Ollama.

### 2.1 Pipeline xử lý 4 bước
`Prompt Builder -> Model Router -> Provider Adapter (GPT-5 / Claude / Gemini / Ollama) -> Output Validator`

1. **Prompt Builder (Chuẩn 6 phần bắt buộc):**
   Mọi prompt template phải xây dựng đầy đủ 6 block theo cấu trúc cố định:
   - `ROLE`: Định danh chuyên gia (ví dụ: Principal Technical Recruiter / Staff Career Coach).
   - `CONTEXT`: Dữ liệu có cấu trúc từ CV/Profile/Qdrant Benchmarks (đã loại bỏ PII nhạy cảm không cần thiết và tối ưu token).
   - `TASK`: Nhiệm vụ chính xác cần thực thi.
   - `CONSTRAINTS`: Ràng buộc chống bịa đặt (`No Hallucination`), chỉ thị ngôn ngữ đầu ra tường minh (`vi` | `en` từ `app/core/i18n.py:build_language_constraint`), giới hạn độ dài, quy tắc JSON Output Only.
   - `OUTPUT_SCHEMA`: JSON Schema sinh trực tiếp từ Pydantic v2 model đích.
   - `VALIDATION`: Tiêu chí tự kiểm tra logic trước khi trả kết quả (ví dụ: `ats_score` nằm trong `0..100`, `roadmap.length >= 12`).

2. **Model Router & Cơ chế Fallback 3 tầng:**
| Tác vụ AI (`feature`) | Model chính (Primary) | Model dự phòng (Fallback) | Timeout cấu hình |
| :--- | :--- | :--- | :--- |
| `resume_ats_analysis` (ATS Score, Summary, Skills, Recommendations) | **GPT-5** (`gpt-5`) | **Claude** (`claude-sonnet-4-20250514`) | `AI_REQUEST_TIMEOUT_SECONDS` (mặc định `7.5s`; dev `15.0s`, SLA < 10s) |
| `career_roadmap` (12-Month Career Roadmap & Certifications) | **GPT-5** (`gpt-5`) | **Claude** (`claude-sonnet-4-20250514`) | `AI_REQUEST_TIMEOUT_SECONDS` |
| `portfolio_generation` & `cv_rewrite` (Portfolio Content & Rewrite) | **Claude** (`claude-sonnet-4-20250514`) | **GPT-5** (`gpt-5`) | `AI_REQUEST_TIMEOUT_SECONDS` |
| `skill_gap_analysis` (Skill Gap Matrix & Priorities) | **Gemini** (`gemini-3.5-flash-lite`) | **Claude** (`claude-sonnet-4-20250514`) | `AI_REQUEST_TIMEOUT_SECONDS` |
| `text_classification` (Role/Skill Classification, Intent Tagging) | **Ollama** (`llama3.2:3b`) | **Gemini** (`gemini-3.5-flash-lite`) | `3.0s` |

   - **Cơ chế Fallback bắt buộc (SAD v1.1 + Tertiary & Intra-Provider Resilience):**
     1. Khi model chính (ví dụ `GPT-5`) trả HTTP 429/5xx, timeout, hoặc JSON sai schema, Router tự động chuyển sang model dự phòng (`Claude`) và ghi `fallback_used = true` trong `ai_usage_logs`.
     2. Khi **cả Primary và Fallback đều chưa cấu hình API key** (`PROVIDER_NOT_CONFIGURED`), AI Gateway tự động chuyển tiếp sang **bất kỳ cloud provider nào đã có key** (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `GEMINI_API_KEY`) để môi trường DEV/Cloud chỉ cần 1 key duy nhất (ví dụ `GEMINI_API_KEY` với `gemini-3.5-flash-lite`) vẫn chạy đủ 100% tính năng AI.
     3. Bên trong `GeminiProvider`, khi gặp lỗi quá tải tạm thời (`HTTP 429/500/502/503/504` hoặc timeout), hệ thống tự động thử tiếp chuỗi model dự phòng (`gemini-3.5-flash-lite` -> `gemini-flash-lite-latest` -> `gemini-3.5-flash`) trước khi trả lỗi.
     4. Nếu không có bất kỳ khóa AI nào được cấu hình, Gateway trả mã lỗi tường minh HTTP `503` (`code: "AI_PROVIDER_NOT_CONFIGURED"`).

3. **Output Validator:**
   - Parse strict JSON -> validate bằng Pydantic v2 schema (`model_validate`).
   - Nếu thiếu trường hoặc sai kiểu dữ liệu -> thực hiện 1 lần JSON Repair / Fallback.
   - Ghi nhận vào bảng `ai_usage_logs` (`user_id`, `feature`, `provider`, `model`, `tokens`, `prompt_tokens`, `completion_tokens`, `cost`, `latency_ms`, `status`, `fallback_used`, `billing_month`).

4. **Qdrant + BGE-M3 Vector Pipeline:**
   - Collections trong Qdrant: `role_skill_benchmarks` (chuẩn kỹ năng bao phủ đủ **4 Nhóm ngành lớn** trong `CAREER_TAXONOMY.md` và 5 User Classes MVP), `resume_chunks` (ngữ nghĩa kinh nghiệm người dùng).
   - Vector dimension: `1024` (BGE-M3), distance metric: `Cosine`.
   - Khi chạy Skill Gap, hệ thống embed kỹ năng từ Profile/CV bằng BGE-M3, truy vấn top-K benchmark từ Qdrant, đưa kết quả vào block `CONTEXT` của Prompt Builder để tránh AI bịa đặt kỹ năng.

---

## 3. Cấu trúc thư mục dự án (Monorepo Folder Structure)

```text
CareerOS/
├── .gemini/
│   └── GEMINI.md                     # Luật kỷ luật Antigravity Agent
├── .github/
│   └── workflows/
│       ├── ci.yml                    # Lint, Typecheck, Pytest, Migration check
│       └── deploy.yml                # Build Docker images & Deploy Hetzner VPS
├── docs/
│   ├── PRD.md
│   ├── UI_UX_SPEC.md
│   ├── ARCHITECTURE.md
│   ├── PLAN.md
│   ├── CAREER_TAXONOMY.md            # Cây ngành nghề chuẩn 3 cấp độ (4 -> 14 -> 59, VI/EN)
│   └── UAT_AND_DR_RUNBOOK.md
├── infra/
│   ├── docker-compose.dev.yml        # Postgres 16, Redis, Qdrant, Ollama, Backend, Celery, Frontend
│   ├── docker-compose.prod.yml       # Production stack + Nginx/Caddy + Prometheus + Grafana
│   ├── prometheus/prometheus.yml
│   ├── grafana/dashboards/
│   └── scripts/
│       ├── backup_db.sh              # Daily pg_dump -> encrypt -> R2 (retain 7 days)
│       └── restore_db.sh             # DR restore verification (RTO < 4h)
├── frontend/                         # Next.js 15 (App Router) — Feature-based
│   ├── package.json
│   ├── tsconfig.json                 # "strict": true
│   ├── tailwind.config.ts
│   ├── next.config.ts
│   └── src/
│       ├── app/
│       │   ├── layout.tsx
│       │   ├── error.tsx
│       │   ├── page.tsx              # Landing Page
│       │   ├── (auth)/
│       │   │   ├── login/page.tsx
│       │   │   ├── register/page.tsx
│       │   │   ├── verify-email/page.tsx
│       │   │   └── forgot-password/page.tsx
│       │   ├── (dashboard)/
│       │   │   ├── layout.tsx        # App Shell (Sidebar + Topbar + Quota Guard)
│       │   │   ├── error.tsx
│       │   │   ├── dashboard/page.tsx
│       │   │   ├── profile/page.tsx
│       │   │   ├── resume/page.tsx
│       │   │   ├── career/page.tsx
│       │   │   ├── portfolio/page.tsx
│       │   │   └── billing/
│       │   │       ├── page.tsx
│       │   │       └── result/page.tsx
│       │   └── p/[slug]/page.tsx     # Public Portfolio Website (SSR)
│       ├── components/
│       │   ├── providers.tsx         # I18nProvider + QueryClientProvider
│       │   ├── ui/                   # Shadcn/UI primitives
│       │   └── shared/               # DashboardShell, UserAvatar, LanguageSwitcher, OutputLanguageSelector, LocalizedPageHeader, EmptyState, QuotaBanner, UpgradePaywallModal, AiProgressStepper
│       ├── features/
│       │   ├── auth/                 # components/, hooks/, schemas.ts, api.ts, session.ts
│       │   ├── dashboard/            # CareerDashboard, DashboardKpiGrid, DashboardActivityPanels
│       │   ├── marketing/            # LandingHomeContent, LandingNavbar, HeroPreviewCard, TargetRolesTabs, PricingSection
│       │   ├── profile/              # ProfileBuilder, AvatarUploadCard, CareerTaxonomySelector, taxonomy.ts, PersonalInfoTab, ExperiencesTab, EducationsTab, SkillsTab, CertificationsTab
│       │   ├── resume/               # ResumeAnalyzerWorkspace, ProfileCvGeneratorPanel, AtsCvPreviewCard, AnalysisResultsGrid, AtsScoreCard, ResumeUploadDropzone
│       │   ├── career/               # CareerCoachWorkspace, RoadmapTimelineTab, SkillGapTab, CertificationsTab, presets.ts (4 industry groups)
│       │   ├── portfolio/            # PortfolioBuilderWorkspace, PortfolioVersionTabs, PortfolioRenderer, PublicPortfolioView, QrCodeDialog
│       │   └── subscription/
│       ├── lib/
│       │   ├── api-client.ts         # Fetch wrapper + Bearer JWT + Auto-Refresh
│       │   ├── query-client.ts
│       │   ├── i18n/                 # types.ts, server.ts, context.tsx, index.ts, dictionaries/*
│       │   └── utils.ts
│       └── types/
│           └── api.ts
└── backend/                          # FastAPI Modular Monolith
    ├── pyproject.toml
    ├── alembic.ini
    ├── Dockerfile
    ├── alembic/
    │   ├── env.py
    │   └── versions/
    │       ├── 001_users.py
    │       ├── 002_profiles.py
    │       ├── 003_resume.py
    │       ├── 004_portfolio.py
    │       ├── 005_career.py
    │       ├── 006_subscription.py
    │       ├── 007_audit.py
    │       ├── 008_profile_avatar.py
    │       ├── 009_career_taxonomy.py
    │       └── 010_portfolio_language.py
    ├── app/
    │   ├── main.py                   # FastAPI app, routers, CORS, Sentry, Prometheus
    │   ├── core/
    │   │   ├── config.py             # Pydantic BaseSettings (.env)
    │   │   ├── database.py           # Async SQLAlchemy engine & Cloud URL normalizer + SSL
    │   │   ├── i18n.py               # OutputLanguage (vi|en) & LLM language constraints
    │   │   ├── security.py           # Supabase ES256 JWKS + HS256 JWT validation & RBAC
    │   │   ├── rate_limit.py         # Redis/Upstash sliding-window rate limiter (dev-safe)
    │   │   ├── storage.py            # Cloudflare R2 S3 client (upload/download/delete) + dev-only .local_storage/ fallback
    │   │   ├── vector.py             # Qdrant + BGE-M3 client
    │   │   ├── celery_app.py         # Celery + Redis config
    │   │   └── exceptions.py         # Standardized error handlers (incl. 503 DATABASE_UNAVAILABLE)
    │   └── modules/
    │       ├── auth/                 # router.py, service.py, schemas.py, models.py
    │       ├── profile/              # router.py, service.py, schemas.py, models.py, avatar.py, taxonomy.py (3-level tree 4->14->59)
    │       ├── resume/               # router.py, service.py, schemas.py, models.py, parser.py, cv_builder.py (Zero-Hallucination & Zero-Mixed-Language PDF/DOCX)
    │       ├── career/               # router.py, service.py, schemas.py, models.py
    │       ├── portfolio/            # router.py, service.py, schemas.py, models.py, pdf_qr.py (fpdf2 + qrcode)
    │       ├── subscription/         # router.py, service.py, schemas.py, models.py, quota.py, tasks.py, gateways/ (vnpay.py, momo.py)
    │       ├── ai_gateway/           # service.py, prompt_builder.py, router.py, validator.py, embeddings.py, seed_benchmarks.py, providers/ (gpt5.py, claude.py, gemini.py, ollama.py), models.py
    │       └── audit/                # service.py, models.py
    └── tests/
        ├── conftest.py
        ├── unit/
        ├── integration/
        └── load/locustfile.py
```

---

## 4. Đặc tả API Contracts (OpenAPI v1.0)

Tất cả endpoint sử dụng tiền tố `/api/v1`. Định dạng thời gian chuẩn ISO-8601 UTC (`2026-12-09T07:00:00Z`).
Response thành công trả JSON envelope `{ "data": ..., "meta": { "request_id": "...", "timestamp": "..." } }`; lỗi trả `{ "error": { "code": "...", "message": "...", "details": [] }, "request_id": "..." }`.

### 4.1 Auth Module (`SF-01`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/auth/register` | Core OpenAPI v1.0 | Public | `201`, `400`, `409`, `422`, `429` |
| `POST /api/v1/auth/login` | Core OpenAPI v1.0 | Public | `200`, `401`, `403`, `422`, `429` |
| `POST /api/v1/auth/refresh` | Core OpenAPI v1.0 | Refresh Token | `200`, `401` |
| `POST /api/v1/auth/logout` | Core OpenAPI v1.0 | Bearer JWT | `200`, `401` |
| `POST /api/v1/auth/verify-email` | Supporting | Public | `200`, `400`, `410` |
| `POST /api/v1/auth/forgot-password` | Supporting | Public | `200`, `429` |
| `POST /api/v1/auth/reset-password` | Supporting | Reset Token | `200`, `400`, `401` |

- **`POST /api/v1/auth/register`**
  - Request: `{ "email": "dev@example.com", "password": "StrongPassword1!", "full_name": "Nguyen Van A", "industry_group_code": "tech-data", "industry_sector_code": "it-software", "specialization_code": "software-development", "user_class": "engineer" }` (`user_class` tùy chọn, tự suy diễn tương thích ngược qua `derive_legacy_user_class` nếu bỏ trống; 3 mã taxonomy được kiểm định phân cấp bằng `validate_taxonomy_codes`, khởi tạo thẳng vào `user_profiles` & Supabase `user_metadata`)
  - Response `201`: `{ "data": { "user_id": "uuid", "email": "dev@example.com", "email_verified": false, "message": "Verification email sent", "industry_group_code": "tech-data", "industry_sector_code": "it-software", "specialization_code": "software-development" } }`
- **`POST /api/v1/auth/login`**
  - Request: `{ "email": "dev@example.com", "password": "StrongPassword1!" }`
  - Response `200`: `{ "data": { "access_token": "jwt...", "refresh_token": "rt...", "token_type": "bearer", "expires_in": 3600, "user": { "id": "uuid", "email": "...", "full_name": "...", "user_class": "engineer", "plan": "free", "industry_group_code": "tech-data", "industry_sector_code": "it-software", "specialization_code": "software-development" } } }`
- **`POST /api/v1/auth/refresh`**
  - Request: `{ "refresh_token": "rt..." }` (hoặc đọc từ HttpOnly Cookie)
  - Response `200`: `{ "data": { "access_token": "jwt_new...", "refresh_token": "rt_new...", "expires_in": 3600 } }`
- **`POST /api/v1/auth/logout`**
  - Request: `{ "refresh_token": "rt..." }` (optional nếu dùng cookie)
  - Response `200`: `{ "data": { "logged_out": true } }`

### 4.2 User Profile Module (`SF-02`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET /api/v1/users/profile` | Core OpenAPI v1.0 | Bearer JWT | `200`, `401`, `404` |
| `PUT /api/v1/users/profile` | Core OpenAPI v1.0 | Bearer JWT | `200`, `400`, `401`, `422` |
| `GET /api/v1/users/career-taxonomy` | Supporting (Taxonomy) | Public | `200` |
| `POST /api/v1/users/profile/avatar` | Supporting (Avatar) | Bearer JWT (`multipart/form-data`, ≤ 5MB JPG/PNG/WebP) | `200`, `400`, `401`, `413`, `422` |
| `DELETE /api/v1/users/profile/avatar` | Supporting (Avatar) | Bearer JWT | `200`, `401` |

- **`GET /api/v1/users/profile` & `PUT /api/v1/users/profile`**
  - Request (`PUT`) / Response `data` (`GET` & `PUT`):
    ```json
    {
      "full_name": "Nguyen Van A",
      "title": "Senior Systems & Cloud Engineer",
      "user_class": "engineer",
      "current_role": "IT Support Specialist",
      "target_role": "Cloud Security Engineer",
      "location": "Ho Chi Minh City, Vietnam",
      "bio": "5 years supporting enterprise Linux and Windows infrastructure.",
      "linkedin_url": "https://linkedin.com/in/nguyenvana",
      "github_url": "https://github.com/nguyenvana",
      "avatar_url": "https://cdn.careeros.ai/avatars/uuid/avatar.png",
      "industry_group_code": "tech-data",
      "industry_sector_code": "it-software",
      "specialization_code": "systems-administration",
      "experiences": [
        { "id": "uuid-optional", "company": "ABC Tech", "position": "IT Support", "start_date": "2022-01-01", "end_date": null, "is_current": true, "description": "Managed 300+ endpoints and AD." }
      ],
      "educations": [
        { "id": "uuid-optional", "institution": "HCMUT", "degree": "Bachelor", "field_of_study": "Computer Engineering", "start_year": 2017, "end_year": 2021 }
      ],
      "skills": [
        { "name": "Linux", "proficiency": "advanced", "years_of_experience": 4 }
      ],
      "certifications": [
        { "id": "uuid-optional", "name": "CompTIA Security+", "issuer": "CompTIA", "issue_date": "2024-06-01", "expiry_date": "2027-06-01", "credential_url": "https://..." }
      ],
      "completeness_score": 85
    }
    ```

### 4.3 Resume Analyzer Module (`SF-03`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/resume/upload` | Core OpenAPI v1.0 | Bearer JWT | `201`, `400`, `401`, `413`, `422` |
| `POST /api/v1/resume/analyze` | Core OpenAPI v1.0 | Bearer JWT + AI Quota | `200`, `401`, `402`, `404`, `422`, `429`, `503` |
| `POST /api/v1/resume/generate-from-profile` | Supporting (ATS CV Builder) | Bearer JWT + AI Quota | `201`, `401`, `402`, `422`, `429`, `503` |
| `POST /api/v1/resume/match-jd` | Supporting (CV-vs-JD Match + DB Persist) | Bearer JWT + AI Quota | `200`, `401`, `402`, `404`, `422`, `429`, `503` |
| `GET /api/v1/resume/{resume_id}/jd-matches` | Supporting (JD Match History — P8.13) | Bearer JWT | `200`, `401`, `404` |
| `GET /api/v1/resume/jd-matches/{match_id}` | Supporting (JD Match Detail — P8.13) | Bearer JWT | `200`, `401`, `404` |
| `POST /api/v1/resume/jd-matches/{match_id}/suggestions/{suggestion_id}/sync` | Supporting (Sync Rewrite to Profile — P8.13, 0 AI credits) | Bearer JWT | `200`, `401`, `404`, `422` |
| `POST /api/v1/resume/cover-letter` | Growth v2.1 (AI Cover Letter) | Bearer JWT + AI Quota | `201`, `401`, `402`, `422`, `429`, `503` |
| `GET /api/v1/resume/cover-letters` | Growth v2.1 (Cover Letter History) | Bearer JWT | `200`, `401` |
| `GET /api/v1/resume` | Supporting | Bearer JWT | `200`, `401` |
| `GET /api/v1/resume/{resume_id}` | Supporting | Bearer JWT | `200`, `401`, `404` |

- **`POST /api/v1/resume/upload`** (`multipart/form-data`, field `file`: `.pdf` | `.docx`, max `10MB`)
  - Response `201`: `{ "data": { "resume_id": "uuid", "file_name": "cv_nguyen_a.pdf", "file_url": "https://cdn.careeros.ai/resumes/...", "file_size_bytes": 245120, "mime_type": "application/pdf", "parse_status": "parsed", "extracted_char_count": 3420, "created_at": "..." } }`
- **`POST /api/v1/resume/analyze`**
  - Request: `{ "resume_id": "uuid", "target_role": "Cloud Security Engineer", "language": "vi" | "en" }` (`target_role` optional, `language` mặc định `"vi"`)
  - Response `200` (< 10s, tương thích 100% OpenAPI v1.0):
    ```json
    {
      "data": {
        "analysis_id": "uuid",
        "resume_id": "uuid",
        "ats_score": 85,
        "score_breakdown": { "keywords": 82, "formatting": 90, "impact": 80, "completeness": 88 },
        "summary": "Experienced IT Support specialist with strong Linux administration...",
        "extracted_skills": ["Linux", "Active Directory", "TCP/IP", "Bash", "Docker"],
        "strengths": ["Clear chronological structure", "Strong troubleshooting metrics"],
        "weaknesses": ["Missing cloud IAM keywords", "Lack of quantified SLA impact"],
        "recommendations": [
          { "priority": "high", "section": "experience", "suggestion": "Quantify ticket resolution SLA (e.g., 98.5% SLA across 300+ users)." }
        ],
        "model_used": "gpt-5",
        "latency_ms": 4210
      }
    }
    ```
- **`POST /api/v1/resume/generate-from-profile`**
  - Request: `{ "target_role": "IT Manager", "language": "vi" | "en", "include_avatar": false }` (mặc định `language = "vi"`, `include_avatar = false` theo chuẩn ATS quốc tế; trả `422 PROFILE_DATA_INSUFFICIENT` nếu hồ sơ chưa có dữ liệu)
  - Engine chống ảo giác 3 lớp + **Zero Mixed-Language Repair Gate** (`backend/app/modules/resume/cv_builder.py`): khóa cứng ngày tháng/liên hệ từ DB theo `source_index`, neo kỹ năng theo `source_index` (`GeneratedCVSkillItemDraft`) để AI dịch chuẩn 100% `VI|EN` mà vẫn chặn kỹ năng bịa đặt + tự khử trùng lặp, quét loại bỏ số liệu ảo không có trong hồ sơ, tự động phát hiện (`find_mixed_language_leaks`) & dịch sửa (`LanguageRepairLLMOutput` + `apply_language_repairs`) mọi ký tự/câu rò rỉ ngôn ngữ, xuất đồng thời **PDF A4 1 cột căn lề trái (`fpdf2`, `align="L"`)** + **Word `.docx` (`python-docx`)** lưu lên R2 (hoặc `.local_storage/` ở dev) và tạo bản ghi `resumes` (`parse_status = "parsed"`) để chấm điểm ATS ngay.
  - Response `201`: `{ "data": { "resume_id": "uuid", "file_name": "CV_ATS_..._VI.pdf", "pdf_url": "...", "docx_url": "...", "language": "vi", "include_avatar": false, "cv_document": {...}, "ats_checklist": [...], "grounding_report": { "strict_grounding_passed": true, "verified_facts_count": 12, "filtered_unverified_skills": [], "unverified_numbers_detected": [], "omitted_empty_sections": [], "language_purity_passed": true, "repaired_mixed_language_fields": [] }, "model_used": "...", "latency_ms": 2100 } }`
- **`POST /api/v1/resume/match-jd`** *(lưu trữ DB tại `resume_jd_matches` & `resume_jd_suggestions` từ P8.13)*
  - Request: `{ "resume_id": "uuid", "job_title": "IT Manager", "job_description": "...", "language": "vi" | "en" }` (`job_description` tối thiểu 40 ký tự)
  - Response `200`: `{ "data": { "match_id": "uuid", "resume_id": "uuid", "file_name": "...", "job_title": "IT Manager", "job_description": "...", "match_score": 78, "summary": "...", "matched_keywords": [...], "missing_keywords": [...], "rewrite_suggestions": [{ "id": "uuid", "section": "...", "current_excerpt": "...", "suggested_rewrite": "...", "reason": "...", "target_profile_section": "summary" | "experience" | null, "target_item_id": "uuid-or-null", "target_label": "...", "sync_status": "unsynced" | "synced", "sync_mode": "replace" | "append" | null, "synced_at": null }], "language": "vi", "model_used": "...", "latency_ms": 2400, "created_at": "..." } }`
- **`POST /api/v1/resume/jd-matches/{match_id}/suggestions/{suggestion_id}/sync`** *(0 lượt AI — P8.13)*
  - Request: `{ "target_section": "summary" | "experience", "target_item_id": "uuid-optional", "mode": "replace" | "append" }`
  - Cập nhật trực tiếp `user_profiles.bio` (≤ 3000 ký tự) hoặc `experiences.description` (≤ 4000 ký tự), thay đúng đoạn gốc tại chỗ nếu khớp hoặc nối dòng mới ở chế độ `append`, đánh dấu `sync_status = "synced"`, ghi `audit_logs` (`resume.jd_suggestion_synced`).

### 4.4 Career Coach Module (`SF-04`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/career/roadmap` | Core OpenAPI v1.0 | Bearer JWT + AI Quota | `200`, `401`, `402`, `422`, `429`, `503` |
| `POST /api/v1/career/skill-gap` | Core OpenAPI v1.0 | Bearer JWT + AI Quota | `200`, `401`, `402`, `422`, `429`, `503` |
| `GET /api/v1/career/roadmap` | Supporting | Bearer JWT | `200`, `401` |
| `PATCH /api/v1/career/roadmap/{roadmap_id}/milestones` | Supporting | Bearer JWT | `200`, `400`, `401`, `404` |
| `POST /api/v1/career/roadmap/{roadmap_id}/draft-deliverable` | Supporting (Deliverable Draft) | Bearer JWT + AI Quota | `200`, `400`, `401`, `402`, `404`, `429`, `503` |

- **`POST /api/v1/career/roadmap`**
  - Request: `{ "current_role": "IT Support", "target_role": "Cloud Security Engineer", "resume_id": "uuid-optional", "language": "vi" | "en", "industry_group_code": "tech-data", "industry_sector_code": "cybersecurity-fintech", "specialization_code": "information-security" }` (`language` mặc định `"vi"`; 3 mã ngành nghề tùy chọn, tự lấy từ `user_profiles` nếu bỏ trống, kiểm định hợp lệ phân cấp 3 cấp)
  - Response `200` (< 10s):
    ```json
    {
      "data": {
        "roadmap_id": "uuid",
        "current_role": "IT Support",
        "target_role": "Cloud Security Engineer",
        "duration_months": 12,
        "roadmap": [
          { "month": 1, "quarter": "Q1", "title": "Linux Hardening & IAM Foundations", "action": "Complete CIS Linux Benchmark lab and configure AWS IAM least-privilege policies.", "deliverable": "GitHub Terraform IAM lab repo", "completed": false }
        ],
        "certification_suggestions": [
          { "name": "AWS Certified Solutions Architect - Associate", "issuer": "AWS", "target_quarter": "Q2", "reason": "Establishes core cloud architecture required before Security Specialty." }
        ],
        "model_used": "gpt-5"
      }
    }
    ```
    *(Ràng buộc Validator: `roadmap.length >= 12`)*
- **`POST /api/v1/career/skill-gap`**
  - Request: `{ "current_role": "IT Support", "target_role": "Cloud Security Engineer", "current_skills": ["Linux", "TCP/IP"], "language": "vi" | "en", "industry_group_code": "tech-data", "industry_sector_code": "cybersecurity-fintech", "specialization_code": "information-security" }` (`language` mặc định `"vi"`; 3 mã ngành nghề tùy chọn)
  - Response `200` (< 10s):
    ```json
    {
      "data": {
        "skill_gap_id": "uuid",
        "readiness_score": 58,
        "matched_skills": ["Linux", "TCP/IP"],
        "missing_skills": [
          { "skill": "AWS IAM & Security Hub", "current_level": "none", "required_level": "advanced", "priority": "high", "recommended_action": "Build multi-account IAM guardrails lab." }
        ],
        "certification_suggestions": [
          { "name": "AWS Certified Security - Specialty", "issuer": "AWS", "priority": "high" }
        ],
        "model_used": "gemini"
      }
    }
    ```

### 4.5 Portfolio Generator Module (`SF-05`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/portfolio/generate` | Core OpenAPI v1.0 | Bearer JWT + AI Quota + Entitlement | `201`, `401`, `402`, `409`, `422`, `429`, `503` |
| `PATCH /api/v1/portfolio/{portfolio_id}/custom-domain` | Supporting (Portfolio Pro) | Bearer JWT + Monthly Premium | `200`, `401`, `402`, `404`, `409`, `422` |
| `GET /api/v1/portfolio` | Supporting | Bearer JWT | `200`, `401` |
| `GET /api/v1/portfolio/public/{slug}?src=direct\|qr\|meta` | Supporting (Public + Analytics) | Public | `200`, `404` |

- **`POST /api/v1/portfolio/generate`**
  - Request: `{ "template": "it_professional" | "data_analyst" | "engineer" | "manager", "slug": "nguyen-van-a-vi", "resume_id": "uuid-optional", "language": "vi" | "en" }` (`language` mặc định `"vi"`; nếu bỏ trống `slug`, backend tự sinh `{base}-vi` / `{base}-en` và upsert độc lập theo `(user_id, language)` — không ghi đè phiên bản ngôn ngữ kia; trả `409 SLUG_ALREADY_TAKEN` nếu cố dùng trùng slug của phiên bản còn lại).
  - Response `201` (khớp 100% khóa `portfolio_url`, `pdf_url`, `qr_url` từ OpenAPI v1.0; `content` chứa toàn bộ dữ liệu đã bản địa hóa 100% bao gồm `localized_location`, `experiences`, `educations`, `certifications` với luật **Zero Mixed-Language** áp dụng đồng bộ cho Web & PDF A4):
    ```json
    {
      "data": {
        "portfolio_id": "uuid",
        "language": "en",
        "template": "engineer",
        "slug": "nguyen-van-a-en",
        "portfolio_url": "https://careeros.ai/p/nguyen-van-a-en",
        "pdf_url": "https://cdn.careeros.ai/portfolios/uuid/portfolio-en.pdf",
        "qr_url": "https://cdn.careeros.ai/portfolios/uuid/qr-en.png",
        "content": { "hero_title": "...", "localized_location": "Ho Chi Minh City, Vietnam", "about": "...", "highlights": [], "projects": [], "experiences": [], "educations": [], "certifications": [], "language": "en" },
        "is_published": true,
        "model_used": "claude"
      }
    }
    ```
  *(Lưu ý môi trường DEV: khi `APP_ENV=development` và chưa cấu hình khóa Cloudflare R2, tệp CV/Avatar/PDF/QR được lưu cục bộ tại `backend/.local_storage/` (gitignored) và phục vụ qua `/api/v1/local-assets/*`; trên UAT/PROD bắt buộc cấu hình R2, nếu thiếu trả `503 STORAGE_NOT_CONFIGURED`. `GET /api/v1/portfolio/public/{slug}` trả về `avatar_url`, `language`, và `alternate_slugs` (vd `{"vi": "...-vi", "en": "...-en"}`) để trang công khai liên kết chéo giữa 2 phiên bản ngôn ngữ thật; `generate_portfolio_pdf` xuất PDF A4 đơn ngữ 100% từ `content` kèm nhúng ảnh đại diện ở Header.)*

### 4.6 Subscription Management Module (`SF-06`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/subscription/checkout` | Core OpenAPI v1.0 | Bearer JWT | `200`, `400`, `401`, `409`, `422` |
| `GET /api/v1/subscription/status` | Core OpenAPI v1.0 | Bearer JWT | `200`, `401` |
| `POST /api/v1/subscription/dev/complete-payment` | Supporting (Dev Sandbox Only) | Bearer JWT (`APP_ENV=development`) | `200`, `401`, `403`, `404` |
| `POST /api/v1/subscription/webhook/vnpay` | Supporting | HMAC-SHA512 Signature | `200`, `400`, `403` |
| `POST /api/v1/subscription/webhook/momo` | Supporting | HMAC-SHA256 Signature | `200`, `400`, `403` |

- **`POST /api/v1/subscription/checkout`**
  - Request: `{ "plan": "premium", "billing_tier": "job_hunt_pass" | "monthly_premium" | "professional", "gateway": "vnpay" | "momo", "return_url": "https://careeros.ai/billing/result" }` (hỗ trợ nâng cấp `free -> job_hunt_pass` 49k/14 ngày, `-> monthly_premium` 99k/30 ngày, `-> professional` 299k/30 ngày)
  - Response `200`: `{ "data": { "payment_id": "uuid", "gateway": "vnpay", "billing_tier": "monthly_premium", "duration_days": 30, "amount": 99000, "currency": "VND", "checkout_url": "...", "sandbox_mode": false, "expires_at": "..." } }`
- **`GET /api/v1/subscription/status`**
  - Response `200`: `{ "data": { "plan": "free", "billing_tier": "free" | "job_hunt_pass" | "monthly_premium" | "professional", "status": "active", "ai_quota_limit": 5, "ai_quota_used": 3, "ai_quota_remaining": 2, "bonus_ai_credits": 0, "is_quota_enforced": true, "sandbox_mode": true, "days_remaining": null, "entitlements": { "unlimited_ai": false, "bilingual_portfolio": false, "custom_domain": false, "portfolio_analytics": false, "priority_ai_gateway": false, "max_portfolios": 1, "linkedin_import": false, "learning_engine": false, "salary_intelligence": false, "salary_executive": false, "leadership_voice_interview": false, "full_career_analytics": false, "executive_analytics_export": false }, "recent_ai_usage": [...], "recent_payments": [...] } }`

---

## 5. Thiết kế Database (PostgreSQL 16 — DDD v1.0)

### 5.1 Quy chuẩn chung cho tất cả 32 bảng (16 MVP + 14 Growth v2.1 + 2 P8.13 JD Match)
- **Primary Key:** `UUID` mặc định `gen_random_uuid()`.
- **Timestamp:** `TIMESTAMPTZ` luôn lưu ở múi giờ **UTC** (`created_at`, `updated_at`, và `deleted_at` cho soft-delete ở các thực thể nghiệp vụ chính).
- **Semi-structured Data:** `JSONB` kèm `GIN` index khi cần tìm kiếm.
- **Đồng bộ tên cột gốc DDD v1.0:** Giữ nguyên 100% các cột định nghĩa trong `04_DDD_CareerOS_AI_v1.0.md` và mở rộng các cột bổ trợ phục vụ thực thi production.

### 5.2 Thứ tự Migration Alembic bắt buộc (13 bước — 32 bảng chuẩn DDD)
`001_users` -> `002_profiles` -> `003_resume` -> `004_portfolio` -> `005_career` -> `006_subscription` -> `007_audit` -> `008_profile_avatar` -> `009_career_taxonomy` -> `010_portfolio_language` -> `011_tiers_portfolio_analytics` -> `012_growth_v21_platform` (14 bảng Growth v2.1: `interview_sessions`, `interview_questions`, `interview_answers`, `salary_reports`, `skill_roi_items`, `cover_letters`, `linkedin_imports`, `career_health_scores`, `career_goals`, `analytics_events`, `learning_plans`, `learning_items`, `referral_accounts`, `referrals` + `subscriptions.bonus_ai_credits` & gói `professional`) -> **`013_resume_jd_matches`** (2 bảng P8.13: `resume_jd_matches`, `resume_jd_suggestions`).

### 5.3 Chi tiết Schema 16 bảng

#### Migration `001_users`
1. **`users`**
   - `id UUID PK`, `supabase_uid UUID UNIQUE`, `email VARCHAR(255) UNIQUE NOT NULL`, `password_hash VARCHAR(255)`, `full_name VARCHAR(150) NOT NULL`, `user_class VARCHAR(32) NOT NULL` (`it_support` | `ot_engineer` | `data_analyst` | `engineer` | `it_manager`), `email_verified BOOLEAN NOT NULL DEFAULT FALSE`, `is_active BOOLEAN NOT NULL DEFAULT TRUE`, `last_login_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
   - Indexes: `idx_users_email`, `idx_users_supabase_uid`.

#### Migration `002_profiles`
2. **`user_profiles`** *(mở rộng ảnh đại diện tại `008_profile_avatar` & cây ngành nghề 3 cấp tại `009_career_taxonomy`)*
   - `id UUID PK`, `user_id UUID UNIQUE NOT NULL FK -> users(id) ON DELETE CASCADE`, `title VARCHAR(200)`, `current_role VARCHAR(120)`, `target_role VARCHAR(120)`, `location VARCHAR(120)`, `bio TEXT`, `linkedin_url VARCHAR(500)`, `github_url VARCHAR(500)`, `avatar_url VARCHAR(500)`, `avatar_object_key VARCHAR(500)`, `industry_group_code VARCHAR(64)`, `industry_sector_code VARCHAR(64)`, `specialization_code VARCHAR(64)`, `completeness_score SMALLINT NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Partial Index: `idx_user_profiles_taxonomy (industry_group_code, industry_sector_code, specialization_code) WHERE specialization_code IS NOT NULL`.
3. **`experiences`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `company VARCHAR(150) NOT NULL`, `position VARCHAR(150) NOT NULL`, `start_date DATE NOT NULL`, `end_date DATE`, `is_current BOOLEAN NOT NULL DEFAULT FALSE`, `description TEXT`, `sort_order SMALLINT NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_experiences_user_id (user_id, start_date DESC)`.
4. **`educations`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `institution VARCHAR(200) NOT NULL`, `degree VARCHAR(120) NOT NULL`, `field_of_study VARCHAR(150)`, `start_year SMALLINT`, `end_year SMALLINT`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_educations_user_id (user_id)`.
5. **`certifications`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `name VARCHAR(200) NOT NULL`, `issuer VARCHAR(150) NOT NULL`, `issue_date DATE`, `expiry_date DATE`, `credential_url VARCHAR(500)`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_certifications_user_id (user_id)`.
6. **`skills`**
   - `id UUID PK`, `name VARCHAR(100) UNIQUE NOT NULL`, `normalized_name VARCHAR(100) UNIQUE NOT NULL`, `category VARCHAR(64)`, `created_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_skills_normalized_name`.
7. **`user_skills`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `skill_id UUID NOT NULL FK -> skills(id) ON DELETE CASCADE`, `proficiency VARCHAR(20) NOT NULL` (`beginner` | `intermediate` | `advanced` | `expert`), `years_of_experience NUMERIC(4,1) NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Constraints & Index: `UNIQUE (user_id, skill_id)`, `idx_user_skills_user_id`.

#### Migration `003_resume`
8. **`resumes`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `file_name VARCHAR(255) NOT NULL`, `file_url VARCHAR(500) NOT NULL`, `r2_object_key VARCHAR(500) NOT NULL`, `mime_type VARCHAR(120) NOT NULL`, `file_size_bytes INTEGER NOT NULL`, `parsed_text TEXT`, `parsed_sections JSONB NOT NULL DEFAULT '{}'`, `parse_status VARCHAR(24) NOT NULL DEFAULT 'pending'` (`pending` | `parsed` | `failed`), `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
   - Index: `idx_resumes_user_created (user_id, created_at DESC)`.
9. **`resume_analysis`**
   - `id UUID PK`, `resume_id UUID NOT NULL FK -> resumes(id) ON DELETE CASCADE`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `target_role VARCHAR(120)`, `ats_score SMALLINT NOT NULL CHECK (ats_score BETWEEN 0 AND 100)`, `score_breakdown JSONB NOT NULL`, `summary TEXT NOT NULL`, `extracted_skills JSONB NOT NULL DEFAULT '[]'`, `strengths JSONB NOT NULL DEFAULT '[]'`, `weaknesses JSONB NOT NULL DEFAULT '[]'`, `recommendations JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`.
   - Indexes: `idx_resume_analysis_resume_id`, `idx_resume_analysis_user_created (user_id, created_at DESC)`.

#### Migration `004_portfolio` *(mở rộng tách biệt VI/EN tại `010_portfolio_language`)*
10. **`portfolios`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `resume_id UUID FK -> resumes(id) ON DELETE SET NULL`, `language VARCHAR(8) NOT NULL DEFAULT 'vi' CHECK (language IN ('vi', 'en'))`, `template VARCHAR(32) NOT NULL` (`it_professional` | `data_analyst` | `engineer` | `manager`), `slug VARCHAR(120) UNIQUE NOT NULL`, `portfolio_url VARCHAR(500) NOT NULL`, `pdf_url VARCHAR(500)`, `qr_url VARCHAR(500)`, `content JSONB NOT NULL`, `is_published BOOLEAN NOT NULL DEFAULT TRUE`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
    - Indexes: `idx_portfolios_slug` (UNIQUE), `idx_portfolios_user_id`, `uq_portfolios_user_language (user_id, language) WHERE deleted_at IS NULL` (UNIQUE).

#### Migration `005_career`
11. **`career_roadmaps`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `resume_id UUID FK -> resumes(id) ON DELETE SET NULL`, `current_role VARCHAR(120) NOT NULL`, `target_role VARCHAR(120) NOT NULL`, `duration_months SMALLINT NOT NULL DEFAULT 12`, `roadmap JSONB NOT NULL`, `certification_suggestions JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
    - Index: `idx_career_roadmaps_user_created (user_id, created_at DESC)`.
12. **`skill_gaps`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `roadmap_id UUID FK -> career_roadmaps(id) ON DELETE SET NULL`, `current_role VARCHAR(120) NOT NULL`, `target_role VARCHAR(120) NOT NULL`, `readiness_score SMALLINT NOT NULL CHECK (readiness_score BETWEEN 0 AND 100)`, `matched_skills JSONB NOT NULL DEFAULT '[]'`, `missing_skills JSONB NOT NULL DEFAULT '[]'`, `certification_suggestions JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`.
    - Index: `idx_skill_gaps_user_created (user_id, created_at DESC)`.

#### Migration `006_subscription`
13. **`subscriptions`**
    - `id UUID PK`, `user_id UUID UNIQUE NOT NULL FK -> users(id) ON DELETE CASCADE`, `plan VARCHAR(20) NOT NULL DEFAULT 'free'` (`free` | `premium`), `status VARCHAR(20) NOT NULL DEFAULT 'active'` (`active` | `past_due` | `canceled` | `expired`), `ai_quota_limit INTEGER DEFAULT 5` (`NULL` khi là `premium`), `started_at TIMESTAMPTZ NOT NULL`, `expires_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
    - Index: `idx_subscriptions_status_expires (status, expires_at)`.
14. **`payments`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `subscription_id UUID NOT NULL FK -> subscriptions(id) ON DELETE CASCADE`, `gateway VARCHAR(20) NOT NULL` (`vnpay` | `momo`), `transaction_id VARCHAR(128) UNIQUE`, `idempotency_key VARCHAR(128) UNIQUE NOT NULL`, `amount INTEGER NOT NULL`, `currency VARCHAR(3) NOT NULL DEFAULT 'VND'`, `status VARCHAR(24) NOT NULL DEFAULT 'pending'` (`pending` | `succeeded` | `failed` | `refunded`), `retry_count SMALLINT NOT NULL DEFAULT 0`, `raw_payload JSONB NOT NULL DEFAULT '{}'`, `paid_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
    - Indexes: `idx_payments_user_created (user_id, created_at DESC)`, `idx_payments_transaction_id`.

#### Migration `007_audit`
15. **`ai_usage_logs`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `feature VARCHAR(48) NOT NULL`, `provider VARCHAR(32) NOT NULL`, `model VARCHAR(64) NOT NULL`, `fallback_used BOOLEAN NOT NULL DEFAULT FALSE`, `tokens INTEGER NOT NULL DEFAULT 0`, `prompt_tokens INTEGER NOT NULL DEFAULT 0`, `completion_tokens INTEGER NOT NULL DEFAULT 0`, `cost NUMERIC(10,6) NOT NULL DEFAULT 0`, `latency_ms INTEGER NOT NULL`, `status VARCHAR(24) NOT NULL` (`succeeded` | `failed`), `billing_month CHAR(7) NOT NULL` (`YYYY-MM`), `error_code VARCHAR(64)`, `created_at TIMESTAMPTZ NOT NULL`.
    - Indexes: `idx_ai_usage_user_month_status (user_id, billing_month, status)` *(phục vụ kiểm tra AI Quota tốc độ O(log n))*, `idx_ai_usage_created (created_at DESC)`.
16. **`audit_logs`**
    - `id UUID PK`, `user_id UUID FK -> users(id) ON DELETE SET NULL`, `action VARCHAR(80) NOT NULL` (vd: `auth.login`, `payment.succeeded`, `subscription.upgraded`, `portfolio.published`, `resume.jd_suggestion_synced`), `resource_type VARCHAR(48) NOT NULL`, `resource_id UUID`, `ip_address INET`, `user_agent VARCHAR(300)`, `metadata JSONB NOT NULL DEFAULT '{}'`, `created_at TIMESTAMPTZ NOT NULL`.
    - Indexes: `idx_audit_logs_user_created (user_id, created_at DESC)`, `idx_audit_logs_action_created (action, created_at DESC)`.

#### Migration `013_resume_jd_matches` *(P8.13 — 2 bảng lưu lịch sử chấm JD & đồng bộ Hồ sơ)*
31. **`resume_jd_matches`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `resume_id UUID NOT NULL FK -> resumes(id) ON DELETE CASCADE`, `job_title VARCHAR(160)`, `job_description TEXT NOT NULL`, `language VARCHAR(8) NOT NULL DEFAULT 'vi'`, `match_score SMALLINT NOT NULL CHECK (match_score BETWEEN 0 AND 100)`, `summary TEXT NOT NULL`, `matched_keywords JSONB NOT NULL DEFAULT '[]'`, `missing_keywords JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `latency_ms INTEGER NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
    - Indexes: `idx_resume_jd_matches_resume_created (resume_id, created_at)`, `idx_resume_jd_matches_user_created (user_id, created_at)`.
32. **`resume_jd_suggestions`**
    - `id UUID PK`, `match_id UUID NOT NULL FK -> resume_jd_matches(id) ON DELETE CASCADE`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `sort_order SMALLINT NOT NULL DEFAULT 0`, `section VARCHAR(80) NOT NULL`, `current_excerpt TEXT NOT NULL`, `suggested_rewrite TEXT NOT NULL`, `reason TEXT NOT NULL`, `target_profile_section VARCHAR(24)` (`summary` | `experience`), `target_item_id UUID`, `target_label VARCHAR(320)`, `sync_status VARCHAR(16) NOT NULL DEFAULT 'unsynced' CHECK (sync_status IN ('unsynced', 'synced'))`, `sync_mode VARCHAR(16)` (`replace` | `append`), `synced_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
    - Index: `idx_resume_jd_suggestions_match (match_id, sort_order)`.

---

## 6. Bảo mật, Vận hành & Khôi phục thảm họa (Security & Operations)

### 6.1 Kiến trúc Bảo mật (Security By Design — OWASP Top 10)
- **Authentication & Authorization:** Xác thực JWT chữ ký **Supabase ES256 JWKS** (`pyjwt[crypto]`, kèm fallback HS256 cho dev/test) tại FastAPI Dependency; kiểm tra quyền sở hữu tài nguyên (IDOR protection: luôn filter `WHERE id = :id AND user_id = :current_user_id`); bật **Row Level Security (RLS)** trên các bảng `public` (32 bảng nghiệp vụ: 16 MVP + 14 Growth v2.1 + 2 P8.13 JD Match, cùng `alembic_version`) trên Supabase Cloud.
- **Database Resilience & CORS Safety:** Chuẩn hóa `DATABASE_URL` sang `postgresql+asyncpg://` + TLS SSL (`database.py`), hỗ trợ Supabase IPv4 Session Pooler, escape `%` -> `%%` trong `alembic/env.py`; xử lý `SQLAlchemyError`/`OSError` bằng HTTP `503 DATABASE_UNAVAILABLE` trong chuỗi CORS middleware (`exceptions.py`).
- **Password & Secrets:** Hashing ủy thác cho Supabase Auth (bcrypt/Argon2); cấm tuyệt đối hardcode secrets; quản lý qua `.env` nạp bằng Pydantic `BaseSettings`, file `.env`, `backend/.env`, `frontend/.env.local` và `backend/.local_storage/` nằm trong `.gitignore`.
- **Rate Limiting (Redis / Upstash TLS Sliding Window):**
  - Auth endpoints (`/auth/login`, `/auth/register`, `/auth/forgot-password`): `10 req / phút / IP`.
  - General API: `120 req / phút / user`.
  - AI endpoints: `10 req / phút / user` (fair-use ngay cả với Premium).
  - Tự động hỗ trợ `rediss://` (Upstash TLS) và bỏ qua an toàn khi Redis offline ở môi trường `development`.
- **Input & File Security:** Validate 100% đầu vào bằng **Zod** (Frontend) và **Pydantic v2** (Backend); kiểm tra magic bytes của file PDF/DOCX trước khi lưu R2; xác thực ảnh đại diện bằng `Pillow` (`verify()` chỉ cho phép JPEG/PNG/WebP ≤ 5MB, từ chối SVG/HTML trả `422`, cắt vuông `512×512` và loại bỏ toàn bộ EXIF/GPS); tạo tên file UUID ngẫu nhiên trên R2 và kiểm tra `Path.is_relative_to()` cho local dev fallback để chống Path Traversal.
- **Transport & Headers:** Bắt buộc **TLS 1.3** (Cloudflare Full Strict); cấu hình CORS whitelist đúng domain frontend; Security Headers (`HSTS`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `CSP`).
- **Payment Integrity & 4-Tier Entitlement Enforcement (P8.7):** Xác thực chữ ký HMAC-SHA512 (VNPay) / HMAC-SHA256 (MoMo), xác minh chính xác số tiền theo gói (`49000` / `99000` / `299000` VND), dùng `idempotency_key` + `SELECT ... FOR UPDATE` chống cộng trùng, Celery retry tối đa 5 lần khi lỗi mạng và ghi log 100% vào `audit_logs`. Toàn bộ 14 cờ quyền lợi (`EntitlementsSummary`) được định nghĩa duy nhất tại `subscription/quota.py` (`get_tier_entitlements` + `require_entitlement`), thực thi nhất quán HTTP `402` (`AI_QUOTA_EXCEEDED`, `FEATURE_REQUIRES_PREMIUM`, `FEATURE_REQUIRES_PROFESSIONAL`) trên `portfolio`, `interview`, `salary`, `linkedin`, `learning`, và `analytics`.

### 6.2 Môi trường triển khai, Backup, Rollback & DR (Runbook v1.0)
- **Môi trường:**
  - `DEV (Cách A — Docker Compose)`: Local **Docker Compose** (đầy đủ Postgres 16, Redis, Qdrant, Ollama, Backend, Celery, Frontend).
  - `DEV (Cách B — Cloud-Dev không cần Docker)`: Chạy trực tiếp `uvicorn` + `next dev` kết nối **Supabase Cloud** (`ap-southeast-1`, IPv4 Session Pooler + ES256 JWKS + RLS), ít nhất 1 AI key (vd: `GEMINI_API_KEY` dùng `gemini-3.5-flash-lite` + retry `503/429`), cờ `AI_QUOTA_ENFORCED=false` (chỉ có hiệu lực khi `APP_ENV=development` để test AI không giới hạn; UAT/PROD luôn bật bắt buộc) và dev storage fallback `.local_storage/`.
  - `UAT`: **Hetzner VPS** (Staging) tách biệt DB & VNPay/MoMo Sandbox.
  - `PROD`: **Cloudflare CDN + Hetzner VPS + PostgreSQL 16 + Redis + Qdrant + Cloudflare R2**.
- **CI/CD (GitHub Actions):** `Feature Branch -> Pull Request -> Code Review & Automated CI (Lint, Typecheck, Pytest, Migration check) -> Merge to main -> Build & Push Docker Image (commit SHA tag) -> SSH Rolling Deploy to Hetzner VPS`.
- **Backup Policy:**
  - PostgreSQL: Cronjob `backup_db.sh` chạy lúc `02:00 UTC` hàng ngày (`pg_dump --format=custom`), mã hóa AES-256, đẩy lên bucket R2 riêng, **lưu giữ 7 ngày gần nhất**.
  - Cloudflare R2: Bật **Bucket Versioning** để khôi phục file CV/PDF/QR bị ghi đè hoặc xóa nhầm.
- **Rollback Strategy:**
  - App Rollback: Re-tag và restart container về Docker Image SHA ổn định trước đó (`docker compose up -d`).
  - DB Rollback: Chạy `alembic downgrade -1` (mọi migration bắt buộc có hàm `downgrade()` kiểm thử được).
- **Disaster Recovery (DR):**
  - **RPO (Recovery Point Objective): ≤ 24 giờ** (căn cứ bản backup PostgreSQL hàng ngày).
  - **RTO (Recovery Time Objective): ≤ 4 giờ** (khởi tạo Hetzner VPS mới, kéo Docker images, chạy `restore_db.sh` từ R2, trỏ lại DNS Cloudflare).


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/ARCH: Thiết kế bổ sung
### Bounded contexts
`admin`, `iam`, `catalog`, `entitlements`, `billing`, `payment`, `configuration`, `audit`, `master_data`, `ai_governance`. Các context không gọi DB repository của nhau; gọi application interface.
### API đề xuất `/api/v1/admin` (cần đối chiếu router hiện hữu trước khi tạo)
`GET /me/permissions`; `GET/POST /plans`; `POST /plans/{id}/submit`; `POST /plans/{id}/approve`; `POST /plans/{id}/publish`; `GET/POST /feature-flags`; `GET /audit-logs`; `GET /payment-reconciliations`; `POST /payment-reconciliations/{id}/resolve`. Billing public: `POST /api/v1/billing/orders`, `POST /api/v1/billing/payment-attempts`, `GET /api/v1/billing/orders/{id}`. Webhook provider có endpoint riêng không dùng JWT, bắt buộc chữ ký.
### RBAC
`role_assignments(subject_id, role_code, scope_type, scope_id)`; platform role không tự suy ra quyền đọc PII. API dependency `require_permission(permission, scope)` và kiểm tra ownership ở query. MFA/step-up cho publish giá, refund và phân quyền.
### Payment state machine
Order `draft→pending→paid|expired|cancelled`; PaymentAttempt `initiated→pending→succeeded|failed|refunded|disputed`; không đảo `paid` chỉ vì browser redirect. Webhook: verify raw body/signature → inbox unique(provider,event_id) → transaction lock → check amount/currency/order → update attempt → grant entitlement once → audit.
### Provider adapters
`create_payment`, `query_status`, `verify_webhook`, `refund` (nếu hỗ trợ), `reconcile`. VNPay/MoMo hiện hữu được bọc adapter; VietQR là chỉ dẫn chuyển khoản, không phải xác nhận thanh toán; ZaloPay/Viettel Money chỉ bật sau hợp đồng, sandbox và kiểm tra chữ ký. Không lưu PAN/CVV.
### Migration bổ sung sau 013
Tạo `roles`, `permissions`, `role_permissions`, `role_assignments`, `admin_audit_events`, `config_versions`, `feature_flags`, `plan_versions`, `plan_entitlements`, `orders`, `payment_attempts`, `payment_webhook_inbox`, `reconciliation_items`, `approval_requests`; tên bảng cuối cùng phải đối chiếu schema live để tránh trùng. Unique provider+transaction, order+idempotency; index audit actor/time; FK và CHECK trạng thái.
### Quy trình triển khai
Expand schema → backfill và kiểm tra đối soát → dual-read nếu cần → canary → chuyển nguồn đọc → contract sau ít nhất một release ổn định. Không tự downgrade migration phá dữ liệu.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---
## Bổ sung `P9.10` (2026-12-14): Kiến trúc Master Data Taxonomy (`018_taxonomy_master_data`)
- **Database Schema (51 bảng — `018_taxonomy_master_data (head)`):**
  - `taxonomy_nodes`: lưu trữ cây phân cấp 3 cấp (`level IN (1,2,3)`, tự tham chiếu `parent_code -> taxonomy_nodes.code`), `name_vi/en`, `description_vi/en`, `legacy_user_class`, `sort_order`, `is_active`, `version`, `deleted_at`. Seed đủ 77 node chuẩn qua `bootstrap_admin.py`.
  - `taxonomy_aliases`: ánh xạ `old_code (UNIQUE) -> canonical_code` kèm từ khóa `alias_vi/en` phục vụ tìm kiếm nhanh và tương thích mã cũ.
- **Backend Module (`backend/app/modules/taxonomy/`):**
  - `TaxonomyMasterService` kết nối `GET /api/v1/users/career-taxonomy` (đọc động node `is_active=true`, fallback an toàn về hằng số 4/14/59) và nhóm endpoint quản trị `/api/v1/admin/taxonomy/*` (RBAC `master_data:read` / `master_data:write`, ghi `admin_audit_events`).
- **Frontend Data Flow:** `useCareerTaxonomyQuery()` (TanStack Query, `staleTime: 10 phút`, `placeholderData: CAREER_TAXONOMY_TREE`) cung cấp Master Data thống nhất cho toàn bộ ứng dụng.


---

## Cập nhật Kiến trúc Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

- **Quy mô thực tế sau Phase 10 (Modular Monolith giữ nguyên 100%):**
  - **Backend API:** **110 API operations / 98 paths** (+6 endpoint mới trên `/api/v1`, **0 breaking changes**):
    1. `GET /api/v1/health/dependencies` — Probe thời gian thực PostgreSQL & Redis.
    2. `POST /api/v1/admin/payment-reconciliations/import-statement` — Nhập sao kê CSV Vietcombank (`payments:reconcile`).
    3. `POST /api/v1/i18n/jobs/{job_id}/retry` — Khởi chạy lại bản dịch lỗi/pending (kiểm tra chủ sở hữu & consent).
    4. `GET /api/v1/admin/ai-ops/summary` — Thống kê AI FinOps theo model/feature & cảnh báo 20%/25% (`ai_governance:read`).
    5. `GET /api/v1/admin/revenue/summary` — Báo cáo doanh thu tách bạch Cash/Recognized/MRR/Refund (`payments:read`).
    6. `GET /api/v1/admin/revenue/export` — Xuất sổ cái tài chính CSV UTF-8 BOM múi giờ `Asia/Ho_Chi_Minh` + UTC (`payments:read`).
  - **Database:** 51 bảng nghiệp vụ (+1 `alembic_version`), Alembic head duy nhất `018_taxonomy_master_data`, 0 destructive migration.
- **Bảo mật & Khả năng chịu lỗi:**
  - `BillingService.approve_reconciliation` dùng `SELECT ... FOR UPDATE` trên `ReconciliationItem` & `Order` + chặn tự duyệt (`SELF_APPROVAL_FORBIDDEN`).
  - `decode_access_token` trích xuất `aal`/`amr`/`mfa_verified_at` từ Supabase JWT và cưỡng chế `iss`/`aud` khi `APP_ENV=production`.
  - Rate Limiting cấu hình động trong `config.py`: Billing `10 đơn/giờ/user`, Admin `120 req/phút/user`.
  - Hợp nhất `quota_ledger.reserve_ai_quota_idempotent` vào FastAPI generator dependency `require_ai_quota` (`SELECT ... FOR UPDATE` trên `subscriptions`, tự `release` khi lỗi, `commit` khi thành công).
  - Non-blocking broker TCP probe (0.15s) trong `i18n/service.py` để không treo event loop khi Redis offline.
- **Observability & Multi-Org Design:**
  - `backend/app/core/metrics.py` xuất các Prometheus counters/gauges (`careeros_dependency_up`, `careeros_payment_reconciliation_mismatch_total`, `careeros_translation_jobs_failed_total`, `careeros_ai_gateway_failures_total`) đồng bộ với 6 alert rules tại `infra/prometheus/alerts.yml`.
  - Thiết kế nền tảng đa tổ chức 8 thực thể (`Organization`, `OrganizationMember`, `OrganizationRole`, `Department`, `Team`, `OrganizationInvitation`, `OrganizationSettings`, `OrganizationAudit`) và mô hình Chủ quyền dữ liệu cá nhân được lưu tại `docs/phase10/P10_ORG_FOUNDATION.md` (Design Only).
