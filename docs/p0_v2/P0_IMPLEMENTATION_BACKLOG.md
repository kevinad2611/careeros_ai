# P0.6 — PRIORITIZED IMPLEMENTATION BACKLOG (WAVES 1–4)

**Ngày lập:** 2026-12-16 | **Nguyên tắc:** Giữ nguyên những gì đã vận hành tốt; chỉ sửa/bổ sung theo bằng chứng P0.

---

## 1. Phân loại Rõ ràng: Giữ nguyên vs. Sửa/Tái cấu trúc vs. Bổ sung

### A. Các thành phần GIỮ NGUYÊN (Không viết lại)
- **Kiến trúc & Hạ tầng:** FastAPI Modular Monolith, Next.js 15 App Router, PostgreSQL 17.12, Supabase Auth (JWT + Step-Up MFA `aal2`), Celery/Redis, Qdrant, Cloudflare R2, Prometheus/Grafana.
- **Thương mại & Thanh toán:** 4 gói dịch vụ (`0 / 49k / 99k / 299k`), Vietcombank P0 + VietQR + CSV Statement Import + Maker-Checker, 4 cổng phụ giữ tắt mặc định.
- **Control Panel lõi:** `AdminShell`, RBAC 6 vai trò / 21 quyền, Feature Flags, Dynamic Config, Audit append-only, `/admin/ai-ops`, `/admin/revenue`, `/admin/reconciliations`, `/admin/taxonomy` (L1–L3).
- **Nền tảng phụ trợ:** `quota_ledger` hợp nhất trong `require_ai_quota`, `BilingualContentService` (`localized_contents` + `translation_jobs` + consent), `Referral`, `Plus Jakarta Sans` + `JetBrains Mono`.

### B. Các thành phần CẦN SỬA / TÁI CẤU TRÚC
1. **Onboarding & Register (`/register`, `auth/schemas.ts`):** Bỏ ép chọn ngành Cấp 1 & 5 vai trò IT/OT; thay bằng 4 mục tiêu khởi đầu (`tìm việc / phát triển / chuyển nghề / chưa rõ`).
2. **Adaptive Profile Wizard (`/profile`, `profile/service.py`):** Ẩn/hiện `github_url`, `LinkedInImportCard`, `education` theo `occupation.profile_config_json`; lưu vị trí hiện tại vào `career_user_positions`.
3. **Resume Studio (`/resume`, `resume/service.py`):** Tách rõ 2 lối vào (*Tạo CV từ hồ sơ* vs *Tải CV sẵn*); dùng rubric đánh giá theo nghề thay vì ép nhãn `ATS Score` cho mọi nghề.
4. **AI Prompts & Benchmarks (`seed_benchmarks.py`, `portfolio/service.py:103`, `core/i18n.py:21`, `analytics/service.py:122,275`, `roadmap-i18n.ts:46`):** Gỡ sạch ví dụ/ngưỡng IT/OT hardcoded, đọc cấu hình động từ Occupation L4.

### C. Các thành phần CẦN BỔ SUNG MỚI
1. **Database:** 15 bảng nghề nghiệp chuẩn hóa chia 3 migration additive (`019`, `020`, `021`).
2. **Control Panel Career Governance:** Occupation L4 CRUD, Job Roles & Levels, Competency Rubrics, Career Path Graph Editor (+ Table View), Transition Requirement Builder, Review & Publication (2-person approval, immutable published version).
3. **Design Governance & Tooling (sau khi duyệt P0):** Cài đặt `ui-ux-pro-max-cli` + `superpowers` skill để chuẩn hóa giao diện WCAG 2.2 AA và responsive `320px → 1440px`.

---

## 2. Lộ trình Thực thi Theo 4 Wave (Có Gate Nghiệm thu)

### Pre-Wave (Ngay sau khi PO duyệt P0)
- **PRE-01:** Cài đặt và kiểm chứng `ui-ux-pro-max-cli` (toàn cục + repo) và `superpowers` skill (không dùng `--force` trước khi xem diff).
- **PRE-02:** PO chốt quyết định màu Primary (`#2563EB` hiện hữu vs `#4F46E5`) và thứ tự migration `019–021 (022 Multi-Org)`.

### Wave 1 — Foundation & Core UX (Ưu tiên P0)
- **W1.1 (DB):** Tạo & kiểm thử migration `019_career_occupations_core` (7 bảng lõi L4 + `career_user_positions` + cột nullable trên `user_profiles`, kèm rollback test).
- **W1.2 (Backend):** `CareerDomainService` (configuration-driven `profile_config`, `rubric_config`, `occupation_glossary`), API `/api/v1/career-domain/*` & `/api/v1/admin/occupations/*` (Draft CRUD + optimistic locking + audit).
- **W1.3 (Frontend — UI/UX Pro Max):** Thống nhất Design Tokens (`globals.css` + Table/Drawer/Badge/Stepper); thiết kế lại `/register` (4 mục tiêu), `/dashboard` (3 hành động ưu tiên), `/profile` (Adaptive Wizard), `/resume` (2 lối vào + đánh giá theo nghề).
- **W1.4 (Control Panel):** Trang `/admin/occupations` (L4 Management + Job Roles & Levels) với Search/Filter/Sort/Pagination & Detail Drawer.
- **W1.5 (QA Gate):** Kiểm thử trên tối thiểu 7 persona (Lao động phổ thông, Kỹ thuật viên OT, Nhân viên kinh doanh, Điều dưỡng, Giáo viên, Đầu bếp, Sinh viên chưa có kinh nghiệm).

### Wave 2 — Career Intelligence (Ưu tiên P1)
- **W2.1 (DB):** Migration `020_career_paths_competencies` (7 bảng: `skill_rubrics`, `role_skills`, `career_path_versions`, `career_path_nodes`, `career_path_edges`, `transition_requirements`, `regulatory_rules`).
- **W2.2 (Backend):** Validator chống chu trình thăng tiến (DAG cycle check), immutable published path, nâng cấp `CareerCoachService`, `InterviewService`, `LearningService` đọc cấu hình động theo nghề + điều kiện hành nghề (`regulatory_rules`).
- **W2.3 (Frontend & Control Panel):** Career Path Graph Editor **kèm Table View tương đương**, Competency Management, Transition Requirement Builder; nâng cấp `/career`, `/interview`, `/learning`.

### Wave 3 — Growth Personalization & Governance (Ưu tiên P1)
- **W3.1 (DB):** Migration `021_career_governance_reviews` (`career_data_reviews` + `salary_benchmarks` có nguồn xác minh).
- **W3.2 (Backend & Control Panel):** Luồng Review & Publication (2-person approval, publication readiness checklist, version comparison, import & version management).
- **W3.3 (Frontend):** Nâng cấp `/salary`, `/analytics`, `/portfolio` hiển thị rõ nguồn dữ liệu & trạng thái sẵn sàng theo nghề; cấm hiển thị số liệu lương/ROI không có nguồn.

### Wave 4 — Enterprise Acceptance & Staging/Production Readiness (Ưu tiên P0)
- **W4.1:** Full Regression (`pytest`, `ruff`, `tsc`, `eslint`, `next build`), Security & RBAC/MFA tests, WCAG 2.2 AA & responsive visual check (`320px, 375px, 768px, 1024px, 1440px`), Playwright E2E full flow cho 7 persona ở cả `VI` và `EN`.
- **W4.2:** Hoàn tất 2 hạng mục hạ tầng Staging từ Phase 10: diễn tập Backup/Restore (`B3`) và nghiệm thu Vietcombank thực tế (`C4`) trước khi trình ký Go-Live Production.
