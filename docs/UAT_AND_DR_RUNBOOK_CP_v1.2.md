# CareerOS AI — UAT Sign-off, Performance & Disaster Recovery Runbook (MVP 1.0)

Tài liệu đối chiếu nghiệm thu **STS v1.0** và quy trình vận hành thực tế theo **Deployment Runbook v1.0** trước và sau khi Go-Live trên **Hetzner VPS + Cloudflare CDN**.

---

## 1. Bảng nghiệm thu 4 Kịch bản UAT cốt lõi (5 User Classes)

| Kịch bản | Nhóm người dùng đại diện | Phạm vi FR | Trạng thái Automated Test |
| :--- | :--- | :--- | :--- |
| **UAT-01: Resume Analysis & ATS CV Builder** | Đa ngành (4 Nhóm ngành) | `FR-011` – `FR-015b` (+ VI/EN PDF/DOCX) | Pass (`test_uat01_resume_upload_and_ai_ats_analysis` + `test_cv_builder_enforces_zero_hallucination_and_renders_ats_pdf_docx` + Live Gemini `1.83s`) |
| **UAT-02: Career Roadmap & Skill Gap** | Đa ngành (4 Nhóm ngành) | `FR-016` – `FR-018` (+ VI/EN, Taxonomy 3 cấp) | Pass (`test_uat02_career_roadmap_12_actions` + taxonomy roadmap test) |
| **UAT-03: Portfolio Generation (VI/EN độc lập)** | Đa ngành (4 Nhóm ngành) | `FR-019` – `FR-021` (+ VI/EN tách biệt + PDF/QR) | Pass (`test_uat03_portfolio_generation_and_assets` + `test_fr019_separate_vi_and_en_slug_collision_and_public_alternate_links`) |
| **UAT-04: Subscription Upgrade (VNPay/MoMo)** | IT Support (Free -> Premium 99k) | `FR-022` – `FR-025` | Pass (`test_uat04_free_quota_402_then_vnpay_upgrade_unlocks_premium`) |

### 1.1 Kết quả kiểm định Local Cloud-Dev, Song ngữ VI/EN, Ảnh đại diện, Cây ngành nghề 3 cấp & Portfolio Độc lập VI/EN (Phase 7)
- **Automated Test Suite:** Backend `66/66 passed` (`pytest -q`, `ruff check .` 0 lỗi — bao gồm unit test `POST /career/roadmap/{id}/draft-deliverable`, `POST /resume/match-jd`, `billing_tier="job_hunt_pass"` 49k/14 ngày, chống ảo giác 3 lớp & xuất PDF/DOCX chuẩn ATS đọc được bằng `pypdf`/`python-docx`, từ chối hồ sơ trống `422`, đăng ký bằng cây ngành nghề 3 cấp + suy diễn `user_class`, ảnh đại diện `Pillow`, tách biệt 2 phiên bản Portfolio VI/EN độc lập + `alternate_slugs` + PDF A4 đơn ngữ nhúng ảnh, cây ngành nghề chuẩn 3 cấp `4 → 14 → 59`, `GeminiProvider` tự retry khi gặp `HTTP 503`, và bật lại kiểm soát quota thực tế `AI_QUOTA_ENFORCED=true`); Frontend `tsc --noEmit` 0 lỗi, `npm run lint` 0 lỗi/0 cảnh báo, `npm run build` biên dịch thành công `15/15` routes.
- **Supabase Cloud (`ap-southeast-1`) Security & Migration Check:** `alembic current` đạt **`010_portfolio_language (head)`** (`portfolios.language` + partial unique index `uq_portfolios_user_language (user_id, language) WHERE deleted_at IS NULL`, cùng `user_profiles` gồm `avatar_url`, `avatar_object_key`, `industry_group_code`, `industry_sector_code`, `specialization_code`); toàn bộ 16 bảng nghiệp vụ + `alembic_version` đã bật **RLS** (`Supabase Security Advisor: 0 errors`), xác thực JWT **ES256 JWKS** hoạt động thực tế qua IPv4 Session Pooler.
- **Live AI Gateway Check:** Kiểm thử thực tế với `GEMINI_API_KEY` (`gemini-3.5-flash-lite` + auto-retry sang `gemini-flash-lite-latest` / `gemini-3.5-flash` khi gặp `503/429`) đạt latency **`1.83s`** (vượt chuẩn KPI `< 10s`), vượt qua kiểm định Pydantic `ATSAnalysisLLMOutput`.
- **Dashboard, Avatar, AI Career Coach Taxonomy & Dual VI/EN Portfolio Smoke Test:**
  - Dashboard đồng bộ dữ liệu thật từ 5 query (`profile`, `subscription`, `resumes`, `career`, `portfolios`), hiển thị badge phiên bản Portfolio đã xuất bản (`VI` / `EN`), tự động cập nhật bộ đếm AI Quota sau mỗi lượt AI, và hiển thị `Dev Unlimited` khi bật `AI_QUOTA_ENFORCED=false` ở `development`.
  - Ảnh đại diện tải lên từ `/profile` hiển thị đồng bộ ngay lập tức trên Topbar (`DashboardShell`), Dashboard, CV Analyzer (`AtsScoreCard`), Portfolio Builder, Public `/p/[slug]` và được nhúng trực tiếp vào file PDF Portfolio A4.
  - Cây ngành nghề 3 cấp độ (`CareerTaxonomySelector`: 4 Nhóm → 14 Ngành → 59 Chuyên ngành, xem [CAREER_TAXONOMY.md](./CAREER_TAXONOMY.md)) đã đồng bộ xuyên suốt toàn dự án: **Đăng ký (`/register`)**, **Chứng thực (`/verify-email`)**, **Đăng nhập (`POST /auth/login`)**, **Hồ sơ cá nhân (`/profile`, bỏ dropdown 5 nhóm IT cũ)**, **AI Resume Analyzer (`/resume`, nạp `career_taxonomy_path` vào AI prompt đa ngành)**, **AI Career Coach (`/career`)**, **Portfolio (`/portfolio`, `/p/[slug]`)**, **Dashboard (`/dashboard`)** và **Landing Page (`/`, 4 Nhóm ngành chuẩn)**.
  - **Portfolio VI / EN tách biệt 100% (Zero Mixed-Language):** Màn hình `/portfolio` tách 2 tab độc lập (`🇻🇳 Portfolio Tiếng Việt (VI)` & `🇬🇧 English Portfolio (EN)`) với slug, Website URL, PDF A4 và QR riêng; toàn bộ Địa điểm, Kinh nghiệm, Học vấn & Chứng chỉ được AI dịch trọn vẹn theo đúng ngôn ngữ đã chọn; trang công khai `/p/[slug]` khóa cứng 100% đơn ngữ và liên kết chéo sang đúng URL của phiên bản còn lại khi xuất bản đủ cả 2 bản.
  - **Tạo CV chuẩn ATS & Chấm điểm CV theo JD:** Màn hình `/resume` gồm 3 chế độ (`Tải lên & Phân tích CV`, `Tạo CV chuẩn ATS từ Hồ sơ` với chống ảo giác 3 lớp + Zero Mixed-Language Repair Gate, và `Chấm điểm CV theo JD` qua `POST /api/v1/resume/match-jd` trả về `%` phù hợp, từ khóa khớp/thiếu & gợi ý sửa từng đoạn).
  - **Tạo nháp tài liệu Lộ trình & Bật kiểm soát Quota thực tế:** Từng mốc lộ trình trên Dashboard & `/career` hiển thị song ngữ VI/EN (`roadmap-i18n.ts`) kèm nút **Tạo nháp tài liệu** (`POST /api/v1/career/roadmap/{id}/draft-deliverable`, sao chép & tải `.md`); `AI_QUOTA_ENFORCED=true` được kích hoạt lại cùng 3 gói dịch vụ rõ ràng trên `/billing` (Miễn phí 5 lượt/tháng, Săn việc 14 ngày 49k, Premium 30 ngày 99k kèm quyền lợi Portfolio nâng cao).
  - Nút chuyển đổi `VI | EN` hoạt động tức thì trên toàn bộ 15 routes (Landing, Auth, Workspace), giữ trạng thái qua SSR cookie `careeros_locale`.

### 1.2 Kết quả kiểm định hiện tại (Growth v2.1 & P8.8 – P8.13)
- **Automated Test Suite:** Backend **`84/84 passed`** (`pytest -q`, `ruff check .` `0` lỗi — gồm kiểm định 32 bảng DDD, 4 gói dịch vụ & 14 cờ entitlements, sửa lỗi 500 LinkedIn Sync, công thức điểm 5 bước Hồ sơ `30/25/15/20/10%`, lưu trữ lịch sử chấm JD vào DB, ánh xạ deterministic đích Hồ sơ và đồng bộ `replace`/`append` có kiểm tra giới hạn ký tự); Frontend `npx tsc --noEmit` (`0` lỗi), `npm run lint` (`0` lỗi/cảnh báo), `npm run build` (**`20/20` routes** biên dịch thành công).
- **Supabase Cloud (`ap-southeast-1`) Migration State:** `alembic current` đạt **`013_resume_jd_matches (head)`** (`32` bảng nghiệp vụ: 16 MVP + 14 Growth v2.1 + 2 P8.13 JD Match), `alembic check` xác nhận không còn sai lệch schema.
- **UI/UX & Accessibility QA:** Đạt chuẩn tương phản **WCAG 2.1 AA** (`--color-text-muted: #64748B`), `0px` tràn ngang trên Mobile `390×844` ở toàn bộ trang, đồng bộ live `document.title` song ngữ `VI / EN`.

---

## 2. Quy trình Load Test trên UAT (`STS v1.0`: 100 – 500 Concurrent Users)

```bash
pip install locust
export LOADTEST_BEARER_TOKEN="<uat_jwt_token>"
export LOADTEST_PUBLIC_SLUG="demo-engineer"

# Giai đoạn 1: 100 concurrent users (5 phút)
locust -f backend/tests/load/locustfile.py --host https://uat.careeros.ai \
  --users 100 --spawn-rate 10 --run-time 5m --headless

# Giai đoạn 2: 500 concurrent users (5 phút)
locust -f backend/tests/load/locustfile.py --host https://uat.careeros.ai \
  --users 500 --spawn-rate 25 --run-time 5m --headless
```

**Tiêu chí Pass bắt buộc:**
- API CRUD p95 **< 2.000 ms**
- AI Endpoints p95 **< 10.000 ms**
- Error Rate **< 1.0%** (`locustfile.py` tự động trả exit code `1` nếu vi phạm SLA).

---

## 3. Lịch Backup tự động, Rollback & Diễn tập DR (`RPO ≤ 24h`, `RTO ≤ 4h`)

### 3.1 Crontab Backup PostgreSQL 16 hàng ngày (`02:00 UTC`, lưu giữ 7 ngày trên Cloudflare R2)
```cron
0 2 * * * set -a && . /opt/careeros/.env && set +a && /opt/careeros/infra/scripts/backup_db.sh >> /var/log/careeros-backup.log 2>&1
```
- Bật **Bucket Versioning** trên Cloudflare R2 cho bucket `careeros-assets` (CV, PDF Portfolio, QR Code) và `careeros-backups`.

### 3.2 Quy trình Rollback khẩn cấp (< 5 phút)
```bash
# Rollback ứng dụng về Docker Image SHA ổn định trước đó
bash /opt/careeros/infra/scripts/rollback_release.sh <PREVIOUS_COMMIT_SHA>

# Rollback kèm 1 bước Alembic migration nếu release có thay đổi schema
bash /opt/careeros/infra/scripts/rollback_release.sh <PREVIOUS_COMMIT_SHA> --downgrade-db
```

### 3.3 Quy trình Diễn tập Disaster Recovery (`RTO ≤ 4h`, `RPO ≤ 24h`)
1. Khởi tạo Hetzner VPS dự phòng (Ubuntu 24.04 + Docker Engine + Docker Compose) (~15 phút).
2. Clone repository, khôi phục file `.env` từ vault bảo mật (~10 phút).
3. Khởi động `postgres`, `redis`, `qdrant` bằng `docker compose -f infra/docker-compose.prod.yml up -d postgres redis qdrant` (~5 phút).
4. Chạy `bash infra/scripts/restore_db.sh postgres/careeros_<LATEST_TIMESTAMP>.dump.enc` để giải mã AES-256 và khôi phục PostgreSQL (~10–20 phút).
5. Khởi chạy `backend`, `celery_worker`, `frontend`, `nginx`, `prometheus`, `grafana` và seed lại Qdrant benchmarks (`python -m app.modules.ai_gateway.seed_benchmarks`) (~10 phút).
6. Cập nhật bản ghi DNS A Record trên Cloudflare CDN trỏ về IP VPS mới (Cloudflare Proxy cập nhật < 2 phút).
7. Xác minh `GET https://careeros.ai/api/v1/health` trả `200 OK` và đăng nhập thành công -> Tổng thời gian thực tế dự kiến **< 1 giờ** (đạt chuẩn `RTO ≤ 4h`).

---

## 5. Kịch bản Kiểm thử 3 Gói Dịch vụ & Cơ chế Đếm Lượt AI 1:1 (P7.16)

1. **Đếm lượt AI chính xác 1:1 (Free Plan — 5 lượt/tháng):**
   - Thực hiện lần lượt 1 lần Tạo CV ATS (có Repair Gate) + 1 lần Tạo Lộ trình 12 tháng & Skill Gap (combo) + 1 lần Chấm CV theo JD + 1 lần Tạo nháp tài liệu + 1 lần Tạo Portfolio VI -> kiểm tra `/billing` hiển thị đúng **`5/5`** và **Nhật ký tiêu hao AI** liệt kê đúng 5 dòng tương ứng (không bị trừ đúp).
   - Bấm gọi AI lần thứ 6 -> nhận HTTP `402` và bật `UpgradePaywallModal` cho chọn `49.000đ/14 ngày` hoặc `99.000đ/30 ngày`.
2. **Nâng cấp Free → Gói Săn việc Ngắn hạn (`49.000đ/14 ngày`):**
   - Chọn gói 14 ngày tại `/billing` -> xác nhận tại `/billing/result?mode=sandbox` -> Dashboard & Billing hiển thị badge **`Săn việc 14 ngày` (`Còn 14 ngày`)**, AI không giới hạn (`∞`); thử tạo bản Portfolio ngôn ngữ thứ 2 hoặc gắn Tên miền riêng trả `402 FEATURE_REQUIRES_PREMIUM`.
3. **Nâng cấp Gói Săn việc Ngắn hạn → Gói Premium Tháng (`99.000đ/30 ngày`):**
   - Chọn `Premium Tháng` tại `/billing` -> xác nhận thành công -> mở khóa đồng thời 2 bản Portfolio VI & EN, lưu được `Tên miền riêng` (`PATCH /portfolio/{id}/custom-domain`), mở `/p/{slug}` và `/p/{slug}?src=qr` xác nhận `view_count` và `qr_scan_count` tăng chính xác 1:1 trên `/portfolio` và `/dashboard`.

---

## 6. Kịch bản Kiểm thử Growth v2.1 (Releases 2.0 – 2.5)
1. **AI Interview Coach (`/interview`):** Tạo phiên 5 câu (1 lượt AI) → trả lời bằng bàn phím hoặc Micro (Voice) → nhận điểm Rubric 4 tiêu chí (không trừ thêm lượt) → bấm Tổng kết để nhận Kế hoạch cải thiện & điểm sẵn sàng phỏng vấn.
2. **Salary Intelligence (`/salary`):** Chạy phân tích cho vị trí/cấp bậc/khu vực → xác nhận hiển thị `Min/Median/P75/Max` VNĐ, Skill ROI, Promotion Forecast và Trends 2024–2028.
3. **AI Cover Letter (`/resume?tab=cover-letter`) & LinkedIn Import (`/profile`):** Sinh thư ứng tuyển từ Hồ sơ + JD, sao chép/tải `.md`; dán hồ sơ hoặc tải LinkedIn PDF trên `/profile`, xem Diff và đồng bộ 1-click.
4. **Learning (`/learning`), Career Analytics (`/analytics`), Referral (`/referral`) & Kiểm thử 4 Gói Dịch vụ (`/billing` — P8.7):**
   - **Tài khoản Miễn phí (`0đ`):** Kiểm tra Sidebar hiển thị thẻ `Miễn phí · 5/5 lượt AI`, dùng được HR/Technical Interview & xem Career Health Score preview tại `/analytics`; kiểm tra `/salary`, `/learning`, LinkedIn card và mục Career Goals hiển thị thẻ khóa `Premium Tháng (99k)`.
   - **Nâng cấp Săn việc Ngắn hạn (`49.000đ/14 ngày` qua Dev Sandbox):** Kiểm tra AI không giới hạn cho CV/JD/Cover Letter/Roadmap/HR-Tech Interview; vẫn giữ khóa 2 Portfolio, LinkedIn Sync, Learning, Salary & Full Analytics.
   - **Nâng cấp Premium Tháng (`99.000đ/30 ngày`):** Kiểm tra mở khóa ngay 2 Portfolio VI & EN, Custom Domain, LinkedIn Sync, Learning Engine, Salary (`Junior → Lead`, hiển thị thẻ khóa `Professional` cho Promotion Forecast & Manager/Director), và Full Career Analytics (Success Score, Alerts, Goals).
   - **Nâng cấp Professional (`299.000đ/30 ngày`):** Kiểm tra mở khóa toàn diện Leadership & Voice Interview (Mic bật), Salary `Manager / Director` + Promotion Forecast + Negotiation Playbook, và tải xuống Báo cáo Executive Career Analytics (`.md`) tại `/analytics`.

---

## 7. Kịch bản Kiểm thử Quy trình 5 Bước Hồ sơ (`/profile`) & 4 Bước CV / Đồng bộ JD (`/resume` — P8.10 – P8.13)
1. **Quy trình 5 bước Hồ sơ (`/profile` — P8.10–P8.11):**
   - Tài khoản mới bắt đầu ở chế độ **Khởi tạo 5 bước**: chỉ mở Bước 1, bấm Bước 3–5 hiển thị cảnh báo lý do cần hoàn thành bước trước; lưu Bước 1 hợp lệ (`Họ và tên` + `Nhóm ngành Cấp 1` + `Vị trí mục tiêu`) chỉ mở tiếp Bước 2.
   - Đang sửa dở một ô rồi bấm chuyển bước / `Quay lại` / `Bỏ qua`: hiển thị hộp xác nhận 3 nút (*Lưu & Chuyển bước* / *Bỏ thay đổi & Chuyển* / *Ở lại*); kiểm tra điểm tổng 5 bước luôn khớp 1:1 thanh `%` đầu trang.
2. **Quy trình 4 bước CV thân thiện người mới (`/resume` — P8.12):**
   - Mặc định mở Bước 1 (*Tạo CV chuẩn ATS*) kèm 2 lối vào nhanh (*Chưa có CV? Bước 1* vs *Đã có file CV? Bước 2*).
   - Kiểm tra **Context Carry-over**: tạo CV ở Bước 1 → bấm sang Bước 2 thấy sẵn CV đó → chấm ATS → sang Bước 3 dán JD → sang Bước 4 thấy sẵn CV, Vị trí mục tiêu và nội dung JD; đổi `VI ↔ EN` trên header không mất dữ liệu đang nhập.
3. **Lưu trữ DB Lịch sử Chấm JD & Đồng bộ vào Hồ sơ (`/resume` Bước 3 → `/profile` — P8.13):**
   - Chấm độ phù hợp theo JD → bấm `F5` reload trang → quay lại Bước 3 thấy kết quả vừa chấm tự động tải lại từ DB (`resume_jd_matches` / `resume_jd_suggestions`); chấm thêm JD thứ 2 để kiểm tra dropdown chọn lại lịch sử các lần chấm cũ.
   - Bấm **`Đồng bộ vào Hồ sơ`** trên 1 thẻ gợi ý → chọn mục đích (`Tóm tắt chuyên môn` hoặc mục `Kinh nghiệm làm việc` cụ thể) và chế độ `Thay thế` / `Bổ sung` → xem trước Trước → Sau → xác nhận → thẻ chuyển sang badge **`Đã đồng bộ`**, không trừ lượt AI, sang `/profile` thấy nội dung mới đúng vị trí.


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/UAT: Ma trận kiểm thử bổ sung
| ID | Kịch bản | Kết quả kỳ vọng |
|---|---|---|
| CP-T01 | Candidate gọi admin API | 403, không lộ dữ liệu |
| CP-T02 | Operator tự gán Super Admin | Bị từ chối, audit |
| CP-T03 | User A đọc order User B | 403/404 không tiết lộ |
| CP-T04 | Tạo gói thiếu chu kỳ | 422, không publish |
| CP-T05 | Admin tự phê duyệt giá mình tạo | Từ chối |
| CP-T06 | Sửa giá sau khi đã bán | Tạo version mới, order cũ không đổi |
| CP-T07 | Quota gọi đồng thời 20 lần | Không vượt giới hạn hoặc trừ trùng |
| CP-T08 | Callback giả chữ ký | Không ghi paid |
| CP-T09 | Callback hợp lệ gửi lặp 10 lần | Một giao dịch, một entitlement |
| CP-T10 | Redirect success nhưng webhook thất bại | Giữ pending |
| CP-T11 | Chuyển khoản sai nội dung/số tiền | Vào hàng đợi đối soát, không auto paid |
| CP-T12 | Refund sau khi kích hoạt | Áp dụng policy, ghi ledger và audit |
| CP-T13 | Kill switch cổng lỗi | Ngừng tạo giao dịch mới, đơn cũ vẫn truy vấn |
| CP-T14 | Rollback feature flag | Hiệu lực không deploy, audit đủ |
| CP-T15 | Đổi taxonomy label | Mã và hồ sơ cũ giữ nguyên |
| CP-T16 | Migration từ snapshot v1 | Không mất bảng/row, ứng dụng v1 vẫn chạy |

### DR và go-live
Backup trước migration, xác minh checksum, thử restore ở môi trường cách ly; RPO ≤24h, RTO ≤4h là mục tiêu cần chứng minh. Canary 5%→25%→100%; theo dõi error rate, paid-vs-settled mismatch, duplicate webhook, audit failures. Rollback image/flag trước; không tự downgrade schema phá dữ liệu. P0/P1 phải hết trước go-live.
### Ký nghiệm thu
Product Owner: phê duyệt giá/quyền lợi; Architect: bảo mật/schema; QA: bằng chứng test; Finance: đối soát; Operations: DR và giám sát. Chưa ký thì trạng thái vẫn là `Implementation approved; production pending verification`.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---
## Bổ sung `P9.10` (2026-12-14): UAT & Rollback cho Master Data Career Taxonomy (`018_taxonomy_master_data`)
- **Kịch bản Kiểm thử Nghiệm thu (`backend/tests/unit/test_taxonomy_master_data.py` — PASS 116/116):**
  1. Seed idempotent đủ **77 node gốc (`4 L1 / 14 L2 / 59 L3`)** không thiếu/trùng.
  2. Tạo mới node L3 dưới L2 hợp lệ, cập nhật nhãn VI/EN tăng `version` và ghi `admin_audit_events`.
  3. Chặn xóa cứng node đang có hồ sơ tham chiếu (`409 TAXONOMY_IN_USE`) và node còn nhánh con (`409 TAXONOMY_HAS_CHILDREN`).
  4. Chặn trùng alias (`409 ALIAS_ALREADY_EXISTS`); ẩn node (`is_active=false`) loại khỏi lựa chọn mới nhưng hồ sơ lịch sử vẫn hiển thị bình thường.
- **Quy trình Rollback `018 → 017`:**
  ```bash
  cd backend
  alembic downgrade 017_bilingual_content_engine
  ```
  *(Xóa sạch 2 bảng additive `taxonomy_aliases` & `taxonomy_nodes`; `GET /api/v1/users/career-taxonomy` tự động fallback về cây chuẩn 4/14/59 tĩnh, không ảnh hưởng dữ liệu `user_profiles`.)*


---

## Cập nhật UAT, DR & Release Gate sau Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

### 1. Bộ Kiểm thử Nghiệm thu tự động (139/139 Backend + 3/3 Playwright Local E2E)
- **Group A (`test_phase10_group_a_security.py` — 11 tests):** Maker-Checker chặn tự duyệt (`403 SELF_APPROVAL_FORBIDDEN`), Step-Up MFA `aal2` cho `plans:publish`/`payments:refund`/`rbac.roles:assign`, kiểm tra JWT `iss`/`aud`, Rate Limit Admin & Billing, chặn dev payment endpoint trên Production.
- **Group B (`test_phase10_group_b_readiness.py` — 2 tests):** Kiểm chứng `GET /api/v1/health/dependencies` và Prometheus metrics.
- **Group C (`test_phase10_group_c_vietcombank.py` — 8 kịch bản):** Thanh toán đúng, sai số tiền, sai mã tham chiếu, thiếu thông tin, trùng `bank_txn_id`, thanh toán chậm sau hạn, đơn hết hạn, hoàn tiền.
- **Group D (`test_phase10_group_d_bilingual.py` + `frontend/e2e/bilingual.spec.ts`):** Lưu VI không mất dữ liệu khi lỗi dịch, audit `i18n.consent.updated`, chặn retry sensitive chưa consent (`403`), Playwright E2E xác minh 0 lỗi console & 0 lọt chữ Việt khi chuyển sang EN.
- **Group E (`test_phase10_group_e_ai_finops.py`):** Idempotent quota reservation không trừ trùng, tự hoàn lượt khi lỗi, KPI `/admin/ai-ops/summary` và ngưỡng cảnh báo 20% / 25% (`auto_action_disabled=True`).
- **Group F (`test_phase10_group_f_revenue.py`):** Xác minh loại trừ `pending`/`refunded` khỏi thực thu, loại trừ gói 14 ngày `job_hunt_pass` khỏi MRR, và xuất Finance CSV đúng múi giờ `Asia/Ho_Chi_Minh` (`+07:00`) + UTC.

### 2. Quy trình Pre-flight & Diễn tập Backup/Restore DR (B3)
- **Kiểm tra trước triển khai Production:**
  ```bash
  python infra/scripts/preflight_prod.py
  ```
- **Diễn tập Backup & Restore trên Staging/VPS Linux (bắt buộc trước Go-Live Production):**
  ```bash
  bash infra/scripts/rehearse_dr_isolated.sh
  ```
  - Mục tiêu nghiệm thu: `RPO ≤ 24 giờ`, `RTO ≤ 4 giờ`, kiểm tra toàn vẹn số bảng & `alembic_version = 018_taxonomy_master_data` trên DB khôi phục cách ly.

### 3. Trạng thái Release Gate hiện hành (`docs/phase10/P10_GO_NO_GO.md`)
- **Staging (`v1.2.0-rc1`):** **GO** (đủ bằng chứng kiểm thử kỹ thuật).
- **Production:** **CONDITIONAL NO-GO** cho tới khi hoàn tất 2 hạng mục vận hành: **(1) Log diễn tập DR (`B3`) trên Staging/VPS** và **(2) Giao dịch thử nghiệm Vietcombank thật + phê duyệt Finance (`C4`)**.
