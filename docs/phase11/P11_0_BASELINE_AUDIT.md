# P11.0 — BÁO CÁO KIỂM TOÁN BASELINE READ-ONLY (PHASE 11 · WAVE A)

**Task ID:** `P11.0` (`P11.0.1` + `P11.0.2` + `P11.0.3`)  
**Chế độ thực thi:** Read-Only Audit (không sửa mã nguồn, không sửa DB, chưa tạo nhánh)  
**Ngày kiểm toán:** 2026-12-18  
**Trạng thái:** `PASS` (đã xác minh đầy đủ baseline và sai lệch)

---

## 1. Xác minh Git Repository (`P11.0.1`)

| Thuộc tính | Giá trị báo cáo (Prompt) | Giá trị thực tế xác minh | Trạng thái |
|---|---|---|---|
| **Remote `origin`** | `https://github.com/kevinad2611/careeros_ai.git` | `https://github.com/kevinad2611/careeros_ai.git` | **KHỚP** |
| **Release Tag `v2.0.0-rc2`** | `52e3af0` | **`52e3af0243224a669f468559298f1f10718b045b`** | **KHỚP 100%** |
| **Nhánh `main` HEAD** | `52e3af0` | **`9708d45b892112ab1cf64d3d7c7e32fb6d021434`** | **TIẾN THÊM +4 COMMITS** |
| **Remote `origin/main`** | `52e3af0` | **`9708d45b892112ab1cf64d3d7c7e32fb6d021434`** | **ĐỒNG BỘ 100% VỚI LOCAL** |
| **Tracked Files** | 673 | **683 files** | +10 files (Backup/Restore + Unified Career Context) |
| **Working Tree** | Sạch | `?? docs/phase11/` (chứa tài liệu gốc `CAREEROS_PHASE11_ENTERPRISE_EXECUTION_MASTER_v1.0.md`) | Sạch mã nguồn |

### Chi tiết 4 commit tiến thêm trên `main` sau tag `v2.0.0-rc2` (`52e3af0..9708d45`)
1. `c492939` — `feat(backup): add Control Panel DB Backup & Step-by-Step Restore (AES-256-GCM, 23:55 schedule, 2-month retention)`
2. `825ae2b` — `docs(github): sync GITHUB_AUDIT_REPORT.md with commit c492939`
3. `0f1d3f1` — `feat(career-context): unify user Occupation L4, level & career context across all 9 app modules`
4. `9708d45` — `fix(profile,resume): seed L4 IT occupations, add YYYYMMDD_HHMM CV prefix, fix CareerContextBar & CTA overflow`

> **Quyết định baseline:** Tag `v2.0.0-rc2` khớp chính xác `52e3af0243224a669f468559298f1f10718b045b` và không bị di chuyển. Nhánh triển khai `phase11/wave-a-ci-db-hardening` sẽ được tách từ `main` (`9708d45`) để bảo toàn toàn bộ 4 commit hợp lệ gần nhất mà không viết lại lịch sử Git.

---

## 2. Xác minh Tài liệu Tham chiếu & Kiến trúc Thực tế (`P11.0.2`)

### 2.1. Trạng thái 7 tài liệu tham chiếu
| Tài liệu | Đường dẫn thực tế | Trạng thái |
|---|---|---|
| `CAREEROS_PHASE11_ENTERPRISE_EXECUTION_MASTER_v1.0.md` | `docs/phase11/CAREEROS_PHASE11_ENTERPRISE_EXECUTION_MASTER_v1.0.md` (46,476 bytes) | **AVAILABLE** |
| `GITHUB_AUDIT_REPORT.md` | `docs/GITHUB_AUDIT_REPORT.md` | **AVAILABLE** |
| `WAVE4_ENTERPRISE_ACCEPTANCE_REPORT.md` | `docs/p0_v2/WAVE4_ENTERPRISE_ACCEPTANCE_REPORT.md` | **AVAILABLE** |
| `CAREEROS_PROJECT_MASTER_DOSSIER.md` | `docs/CAREEROS_PROJECT_MASTER_DOSSIER.md` | **AVAILABLE** |
| `DATABASE_SCHEMA_CURRENT.md` | `docs/DATABASE_SCHEMA_CURRENT.md` | **AVAILABLE** |
| `database_schema_current.sql` | `docs/database_schema_current.sql` | **AVAILABLE** |
| `P10_GO_NO_GO.md` | `docs/phase10/P10_GO_NO_GO.md` | **AVAILABLE** |

### 2.2. Danh mục Kiến trúc Thực tế
- **Backend (`backend/`):** FastAPI `0.166.0`, SQLAlchemy `2.1.10`, Alembic `1.20.1`, entry point `backend/app/main.py`, DB config `backend/app/core/database.py`, Celery `backend/app/core/celery_app.py`, Alembic `backend/alembic/env.py` + `versions/001..021`, `backend/Dockerfile` (`python:3.12-slim`, non-root `appuser`).
- **Frontend (`frontend/`):** Next.js `15.5.29` App Router, `frontend/Dockerfile` (`node:22-alpine`, non-root `nextjs`), Playwright E2E `frontend/e2e/bilingual.spec.ts`.
- **Database (PostgreSQL 17.12 live read-only):**
  - `PostgreSQL 17.12 on aarch64-unknown-linux-gnu`
  - **68 bảng** (`67` bảng nghiệp vụ + `1` `alembic_version`), **91 Foreign Keys**, **38 Unique Constraints**, **630 Check Constraints**, **180 Indexes**, **0 Triggers**, **0 RLS Policies** trên schema `public` (auth & isolation xử lý ở tầng FastAPI RBAC + `user_id` ownership).
  - Extensions: `pg_stat_statements`, `pgcrypto`, `plpgsql`, `supabase_vault`, `uuid-ossp`.
  - Alembic: `heads` = `current` = `021_career_governance_reviews (head)`, `alembic check` = `No new upgrade operations detected.`
- **CI/CD & Infra:** `.github/workflows/ci.yml`, `.github/workflows/deploy.yml`, `infra/docker-compose.prod.yml`, `infra/scripts/{backup_db.sh,restore_db.sh,rehearse_dr_isolated.sh,rollback_release.sh,preflight_prod.py}`.

---

## 3. Ma trận Sai lệch & Khoảng trống (`P11.0.3` — Gap Analysis)

| Yêu cầu | Báo cáo | Thực tế | Sai lệch | Mức độ | Hành động Wave A |
|---|---|---|---|---|---|
| **Baseline SHA vs HEAD** | `52e3af0` | Tag `v2.0.0-rc2` = `52e3af0`; `main` = `9708d45` | +4 commits hợp lệ trên `main` (`161` tests, `36` pages, `136` API ops) | **P3** | Ghi nhận minh bạch, tách nhánh từ `9708d45` |
| **CI `npm ci \|\| npm install`** | Chưa sửa | `.github/workflows/ci.yml:28` và `frontend/Dockerfile:4` vẫn dùng `npm ci \|\| npm install` | Fallback che giấu lỗi lệch lockfile | **P1** | Thay bằng `npm ci` nghiêm ngặt |
| **CI Least-Privilege & Timeout** | Chưa kiểm tra | `ci.yml` chưa khai báo `permissions: contents: read`, chưa có `timeout-minutes` | Thiếu giới hạn quyền & timeout job | **P1** | Bổ sung `permissions` tối thiểu & `timeout-minutes` |
| **CI PostgreSQL 17 Migration Check** | Mới chạy `alembic heads` | `ci.yml` chưa có service container `postgres:17`, chưa chạy `upgrade head` + `alembic check` | Không phát hiện lỗi migration & schema drift trong CI | **P0** | Bổ sung job `db-migration-ci` với `postgres:17` |
| **CI Secret & Dependency Scanning** | Chưa có trong CI | Chưa có Gitleaks, `pip-audit`, `npm audit`, Trivy, Dependabot | Thiếu lớp kiểm soát bảo mật tự động | **P1** | Bổ sung job `security-ci` (Gitleaks + `pip-audit` + `npm audit`) & `.github/dependabot.yml` |
| **Release Gate trên `deploy.yml`** | Trigger theo `v*` | `deploy.yml` build & deploy ngay khi đẩy tag `v*`, **chưa gọi CI/Security gate**, chưa có `concurrency`, deploy bằng mutable `:sha` thay vì immutable `@sha256:` digest | Tag chưa chứng minh CI PASS; có thể deploy chồng chéo | **P0** | Chuyển `ci.yml` hỗ trợ `workflow_call`, buộc `deploy.yml` gọi `ci` trước khi build, thêm `concurrency`, deploy bằng **immutable digest**, tách Staging smoke & Production approval |
| **GitHub Branch Protection & Prod Approval** | Chưa bật | Không có quyền GitHub Web Admin / `gh` CLI chưa cài trên máy local | Không thể xác minh/cấu hình trực tiếp Settings trên GitHub | **P0 (`BLOCKED`)** | Đánh dấu `BLOCKED`, xuất runbook cấu hình chi tiết cho Repo Admin |
| **Frontend `npm audit` (High)** | Chưa đánh giá | `2 High` (`postcss` trong `next@15.5.29`, `zod <4.6.6`) + `1 Moderate` — đều yêu cầu breaking major (`next@16`, `zod@4`) | Cần đánh giá exploitability & quyết định quản trị rủi ro | **P1** | Ghi nhận chi tiết trong `P11_WAVE_A_SECURITY_FINDINGS.md`, không tự động phá vỡ major version |
| **Rollback Script (`--downgrade-db`)** | Có script | `infra/scripts/rollback_release.sh` cho phép `--downgrade-db` nhưng không cảnh báo mất dữ liệu & chưa hỗ trợ digest | Cần phân tách rõ App Rollback vs DB Recovery | **P1** | Cập nhật `rollback_release.sh` hỗ trợ immutable digest và chặn auto-downgrade DB |

---

## 4. Bằng chứng thực thi P11.0
- Lệnh Git read-only: exit code `0` (`HEAD = 9708d45b892112ab1cf64d3d7c7e32fb6d021434`, `v2.0.0-rc2 = 52e3af0243224a669f468559298f1f10718b045b`).
- Alembic read-only: `alembic heads`, `alembic current`, `alembic check` → exit code `0`, `021_career_governance_reviews (head)`, `No new upgrade operations detected.`
- PostgreSQL 17.12 introspection: exit code `0`, `68` tables, `91` FKs, `38` uniques, `630` checks, `180` indexes.
- `npm audit --omit=dev --audit-level=high`: exit code `1` (`2 High`, `1 Moderate` — đều thuộc breaking major upgrade).
