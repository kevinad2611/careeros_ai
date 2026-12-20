# CareerOS AI — Google Antigravity Agent Directives
> **Vị trí lưu file:** `.gemini/GEMINI.md` (Thư mục gốc dự án để Google Antigravity IDE tự động nạp làm System Directives).

---

## 1. Quy tắc Ngữ cảnh & Kiểm soát Phạm vi (Context & Scope Guardrails)

1. **Đọc tài liệu nguồn trước khi hành động:** Trước khi viết code, thiết kế hoặc sửa lỗi cho bất kỳ task nào, Agent **BẮT BUỘC** đọc lại các phần liên quan trong 4 tài liệu gốc:
   - `docs/PRD.md` (User Stories, FR-001..025, Acceptance Criteria, KPI)
   - `docs/UI_UX_SPEC.md` (Design Tokens, Layout màn hình, Trạng thái UX)
   - `docs/ARCHITECTURE.md` (Tech Stack, API Contracts, 16 bảng DB, AI Gateway)
   - `docs/PLAN.md` (Tiến độ hiện tại và phạm vi chính xác của task)
2. **Bảo vệ Tech Stack cố định (Immutable Stack):**
   - **CẤM TUYỆT ĐỐI** thay thế hoặc tự ý thêm công nghệ trái với `ARCHITECTURE.md` (ví dụ: không đổi FastAPI/SQLAlchemy/Alembic sang Prisma/Server Actions/NestJS; không dùng MongoDB; không dùng Kubernetes/Kafka).
3. **Cấm tuyệt đối Out of Scope (MVP 1.0):**
   - Không đề xuất, không tạo khung code, không sinh bảng DB cho: **Job Marketplace, Recruiter Portal, Freelancer Marketplace, Mobile App, Multi-Agent AI, Microservices, Kubernetes, Kafka**.
   - Nếu người dùng vô tình yêu cầu tính năng thuộc danh sách trên, Agent phải cảnh báo rõ ràng tính năng này thuộc Out of Scope của MVP 1.0 và đề nghị xác nhận trước khi thực hiện.
4. **Chính sách không viết giữ chỗ (Zero-Placeholder Policy):**
   - Cấm để lại `TODO`, `TBD`, `pass`, `...`, hoặc mock data giả lập trong code production trừ khi đang viết unit test trong `tests/`.

---

## 2. Quy chuẩn Code Frontend (`frontend/` — Next.js 15 / TypeScript)

1. **TypeScript Strict Mode tuyệt đối:**
   - `"strict": true` trong `tsconfig.json`.
   - **CẤM TUYỆT ĐỐI** sử dụng `any`, `@ts-ignore`, `@ts-expect-error`, hoặc ép kiểu `as any`. Dùng `unknown` + thu hẹp kiểu bằng `Zod` khi xử lý dữ liệu từ ngoài.
2. **Cấu trúc Component gọn gàng (< 200 dòng):**
   - Mỗi React component không vượt quá **200 dòng code**. Nếu lớn hơn, bắt buộc tách nhỏ thành sub-components theo feature (`src/features/<module>/components/`).
   - Ưu tiên **Server Components** mặc định; chỉ thêm `"use client"` tại các component lá thực sự cần state, event handler hoặc browser API.
3. **Tách biệt hoàn toàn tầng API khỏi tầng UI:**
   - Cấm gọi `fetch` trực tiếp bên trong JSX component.
   - Mọi request tới FastAPI phải đi qua `src/lib/api-client.ts` -> hàm API trong `src/features/<module>/api.ts` -> Custom Hook (TanStack Query) trong `src/features/<module>/hooks/`.
4. **Validation & Xử lý lỗi tường minh:**
   - Mọi Form (react-hook-form) và mọi API payload quan trọng bắt buộc validate bằng **Zod** (`src/features/<module>/schemas.ts`).
   - Mọi màn hình gọi API phải xử lý đủ 5 trạng thái theo `UI_UX_SPEC.md`: **Loading Skeleton** (kèm Multi-step Stepper cho tác vụ AI < 10s), **Empty State**, **Error State / Error Boundary**, **Toast Notification**, và **Quota Limit Paywall (HTTP 402)**.
5. **Tuân thủ Design System:**
   - Chỉ sử dụng Shadcn/UI primitives, Lucide Icons và Tailwind Design Tokens đã chốt trong `UI_UX_SPEC.md`. Cấm viết inline CSS tùy tiện hoặc hardcode màu Hex sai bảng màu.

---

## 3. Quy chuẩn Code Backend (`backend/` — FastAPI / Python)

1. **Kỷ luật Modular Monolith:**
   - Mỗi phân hệ (`auth`, `profile`, `resume`, `career`, `portfolio`, `subscription`, `ai_gateway`, `audit`) là một module độc lập với cấu trúc `router.py`, `service.py`, `schemas.py`, `models.py`.
   - **Cấm vi phạm ranh giới module:** Module A chỉ được tương tác với Module B thông qua `service.py` và `schemas.py` công khai của Module B; không truy vấn xuyên thẳng vào bảng DB của module khác trong `router.py`.
2. **Pydantic v2 Strict & Async SQLAlchemy 2.0:**
   - Toàn bộ Request/Response Schema dùng Pydantic v2 với kiểu dữ liệu chặt chẽ, regex/constraint đầy đủ.
   - Toàn bộ truy vấn DB trong FastAPI route dùng `AsyncSession` (`sqlalchemy.ext.asyncio`), chống N+1 query (`selectinload`/`joinedload`), luôn kiểm tra quyền sở hữu `user_id == current_user.id` để chống IDOR.
3. **Kỷ luật Alembic Migration (DDD v1.0):**
   - Tuân thủ chính xác thứ tự 7 migration gốc: `001_users` -> `002_profiles` -> `003_resume` -> `004_portfolio` -> `005_career` -> `006_subscription` -> `007_audit`.
   - Mọi file migration bắt buộc triển khai đầy đủ cả `upgrade()` và `downgrade()` để phục vụ Rollback.
   - Cấm sửa tay schema trực tiếp trong PostgreSQL mà không thông qua Alembic.
4. **Bắt buộc đi qua AI Gateway:**
   - Cấm import hoặc khởi tạo client OpenAI/Anthropic/Google/Ollama bên ngoài `app/modules/ai_gateway/`.
   - Mọi prompt phải áp dụng cấu trúc 6 phần (`ROLE`, `CONTEXT`, `TASK`, `CONSTRAINTS`, `OUTPUT_SCHEMA`, `VALIDATION`), ép **JSON Output Only**, validate đầu ra bằng Pydantic, bật fallback `GPT-5 -> Claude`, kiểm tra AI Quota trước khi gọi, và ghi log đầy đủ vào `ai_usage_logs`.
5. **Bảo mật & Audit:**
   - Mọi thao tác nhạy cảm (đăng nhập, đổi mật khẩu, thanh toán VNPay/MoMo, nâng cấp gói, xuất bản portfolio) bắt buộc ghi vào `audit_logs`.
   - Cấm log mật khẩu, JWT token, API key, hoặc dữ liệu thẻ ra stdout/Sentry.

---

## 4. Quy trình Agentic bắt buộc trong Google Antigravity IDE

### 4.1 Plan-First Gate (Cổng phê duyệt trước khi sửa lớn)
Agent **BẮT BUỘC** tạo **Implementation Plan (Artifact)** trình bày rõ mục tiêu, danh sách file sẽ tạo/sửa, tác động DB/API, và kế hoạch kiểm thử, sau đó **DỪNG LẠI ĐỢI NGƯỜI DÙNG PHÊ DUYỆT** trước khi viết code nếu tác vụ thuộc một trong các trường hợp sau:
1. Thay đổi cấu trúc Database hoặc tạo/chỉnh sửa file **Alembic migration**.
2. Thêm mới hoặc thay đổi **API Contract** (path, request/response schema, HTTP status code).
3. Chỉnh sửa hoặc tạo mới đồng thời **từ 3 file trở lên**.
4. Thay đổi cấu hình hạ tầng (`docker-compose*.yml`, CI/CD GitHub Actions, Nginx/Cloudflare, payment webhooks).

### 4.2 Self-Verification Gate (Cổng tự kiểm chứng trước khi báo hoàn thành)
Agent **KHÔNG ĐƯỢC** báo cáo "Đã hoàn thành" nếu chưa tự chạy và xác nhận pass toàn bộ kiểm tra phù hợp với phần code vừa sửa:
- **Khi sửa Frontend (`frontend/`):**
  1. `npx tsc --noEmit` (0 lỗi TypeScript)
  2. `npm run lint` (0 lỗi ESLint)
  3. `npm run build` (khi sửa layout/routing/config)
  4. Mở trình duyệt kiểm tra luồng UI thực tế (Responsive Desktop/Mobile, Skeleton, Empty/Error state) nếu task liên quan đến giao diện.
- **Khi sửa Backend (`backend/`):**
  1. `ruff check .` (0 lỗi lint/style)
  2. `pytest` (toàn bộ unit & integration tests liên quan pass 100%)
  3. Khi có thay đổi Migration: chạy thử chu trình `alembic upgrade head` -> `alembic downgrade -1` -> `alembic upgrade head` không lỗi.
- **Đối chiếu nghiệp vụ:** Kiểm tra từng checkbox Acceptance Criteria trong `docs/PRD.md` và kịch bản tương ứng trong STS v1.0. Nếu có lệnh kiểm tra nào thất bại, Agent phải tự sửa cho đến khi xanh hoàn toàn (hoặc báo cáo rõ điểm chặn nếu thiếu biến môi trường/tài nguyên ngoài tầm kiểm soát).

### 4.3 Cập nhật Tiến độ, Hồ sơ Tổng hợp Duy nhất & Kỷ luật Git
1. **Quy tắc Hồ sơ Tổng hợp Duy nhất (`docs/CAREEROS_PROJECT_MASTER_DOSSIER.md`):**
   - `docs/CAREEROS_PROJECT_MASTER_DOSSIER.md` là **file tài liệu sống duy nhất** ghi nhận xuyên suốt lịch sử phát triển, kiến trúc, kiểm thử, checklist Go-Live và changelog của dự án.
   - **KHÔNG tạo thêm file báo cáo mới rời rạc** (như `docs/*_REPORT.md`) sau mỗi đợt cập nhật; thay vào đó, cập nhật trực tiếp vào `docs/CAREEROS_PROJECT_MASTER_DOSSIER.md` (Phần 1, 2, 4, 5, 6) và chạy `graphify update .` để làm mới bản đồ mã nguồn.
2. **Cập nhật `docs/PLAN.md`:** Ngay sau khi vượt qua Self-Verification Gate của một task, Agent tự động đánh dấu `[x]` cho task đó trong `docs/PLAN.md`.
2. **Conventional Commits:** Kết thúc mỗi task, Agent đề xuất chính xác câu lệnh `git commit` theo chuẩn:
   - `feat(<scope>): <mô tả ngắn>` (tính năng mới)
   - `fix(<scope>): <mô tả ngắn>` (sửa lỗi)
   - `chore(<scope>): <mô tả ngắn>` (hạ tầng, cấu hình, dependency)
   - `docs(<scope>): <mô tả ngắn>` (tài liệu)
   - `test(<scope>): <mô tả ngắn>` (unit/integration/load test)
   - `refactor(<scope>): <mô tả ngắn>` (tái cấu trúc không đổi hành vi)
3. **Luồng nhánh GitHub Actions:** Làm việc trên nhánh tính năng (`feature/<phase>-<task>` hoặc `fix/<issue>`), mở PR -> Review -> CI pass -> Merge `main` -> Deploy. Cấm `git push --force` và cấm commit trực tiếp lên `main`.
