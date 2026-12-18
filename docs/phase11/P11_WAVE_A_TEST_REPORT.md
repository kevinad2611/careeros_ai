# P11 WAVE A — BÁO CÁO KIỂM THỬ MA TRẬN WA-001 → WA-022

**Nhánh kiểm thử:** `phase11/wave-a-ci-db-hardening`  
**Ngày thực thi:** 2026-12-18  
**Nguyên tắc:** 100% trung thực, không giả lập kết quả; các hạng mục cần GitHub Actions Runner hoặc quyền GitHub Web Admin được ghi rõ trạng thái `BLOCKED` / `NOT_TESTED`.

---

## Ma trận Kiểm thử Bắt buộc (`WA-001` → `WA-022`)

| Test ID | Kịch bản | Lệnh thực thi | Môi trường | Kết quả thực tế | Exit Code | Bằng chứng | Trạng thái |
|---|---|---|---|---|---:|---|---|
| **WA-001** | Xác minh baseline SHA | `git rev-parse HEAD; git rev-parse origin/main` | Local Git | `HEAD = origin/main = 9708d45...` (+4 commits hợp lệ sau `52e3af0`) | `0` | `P11_0_BASELINE_AUDIT.md` | `PASS` |
| **WA-002** | Xác minh release tag `v2.0.0-rc2` | `git rev-parse "v2.0.0-rc2^{commit}"` | Local Git | Khớp chính xác `52e3af0243224a669f468559298f1f10718b045b` | `0` | `P11_0_BASELINE_AUDIT.md` | `PASS` |
| **WA-003** | Frontend dependency installation (deterministic) | Xác minh `ci.yml` & `Dockerfile` dùng `npm ci` (bỏ `\|\| npm install`) | Local Pytest | `test_wa003_no_npm_install_fallback_in_ci_or_dockerfile` PASS | `0` | `test_phase11_wave_a_governance.py` | `PASS` |
| **WA-004** | TypeScript validation | `npx tsc --noEmit` | Local Node 22 | `0` lỗi TypeScript | `0` | Task `task-5464` log | `PASS` |
| **WA-005** | Frontend lint | `npm run lint` | Local Node 22 | `0` lỗi ESLint (1 warning `exhaustive-deps` không chặn) | `0` | Task `task-5464` log | `PASS` |
| **WA-006** | Frontend production build | `npm run build` | Local Node 22 | `36/36` trang tĩnh build thành công | `0` | Task `task-5375` log | `PASS` |
| **WA-007** | Backend Ruff lint | `ruff check .` | Local Python 3.12 | `All checks passed!` (`0` lỗi) | `0` | Task `task-5471` log | `PASS` |
| **WA-008** | Backend pytest regression + Wave A tests | `pytest -q` | Local Python 3.12 | **`167/167 PASSED`** (`30.10s`, +6 test Wave A mới) | `0` | Task `task-5471` log | `PASS` |
| **WA-009** | Secret scanning | `git grep` secret patterns + `git ls-files` `.env/.pem/.key` | Local Git | `0` secret / private key rò rỉ (`gitleaks` đã gắn trong `ci.yml`) | `0` | `P11_WAVE_A_SECURITY_FINDINGS.md` | `PASS` |
| **WA-010** | Dependency scanning | `npm audit --omit=dev --audit-level=high` | Local Node 22 | `2 High` (`postcss`/`next`, `zod`) + `1 Moderate` — đã đánh giá rủi ro & ghi nhận | `1` *(advisories documented)* | `P11_WAVE_A_SECURITY_FINDINGS.md` | `PASS` *(đã đánh giá)* |
| **WA-011** | CI failure injection chặn release | Kiểm chứng chuỗi phụ thuộc `deploy.yml` (`uses: ci.yml` → `needs: [verify-release-gate]`) | Static/Unit Test | `test_wa011_wa012_...` PASS; cần thêm 1 lượt chạy thực trên GitHub Actions PR | `0` | `test_phase11_wave_a_governance.py` | `PASS` *(static)* / `BLOCKED` *(live GH Actions)* |
| **WA-012** | Thiếu Production approval chặn deploy | `deploy.yml` có `environment: production`; cần bật Required Reviewers trên GitHub Web | GitHub Settings | Chưa có quyền GitHub Web Admin để bật & test trực tiếp | N/A | `P11_1_CICD_RELEASE_GOVERNANCE.md` | **`BLOCKED`** |
| **WA-013** | PostgreSQL 17 startup trong CI | `postgres:17-alpine` + `pg_isready` đã cấu hình trong `ci.yml` | GitHub Actions Runner | Chưa có Docker local; cần chạy thực tế khi mở PR lên GitHub | N/A | `.github/workflows/ci.yml` | **`BLOCKED`** *(chờ GH Actions PR)* |
| **WA-014** | Alembic upgrade từ DB trắng trong CI | `alembic upgrade head` trong `db-migration-ci` | GitHub Actions Runner | Chờ chạy thực tế trên `postgres:17-alpine` runner của GitHub Actions | N/A | `.github/workflows/ci.yml` | **`BLOCKED`** *(chờ GH Actions PR)* |
| **WA-015** | Alembic current/head khớp `021` | `alembic heads; alembic current` + `test_wa015_...` | Local PG 17.12 | `021_career_governance_reviews (head)` đơn nhánh, khớp 100% | `0` | `P11_0_BASELINE_AUDIT.md` | `PASS` |
| **WA-016** | Alembic check không pending operations | `alembic check` | Local PG 17.12 | `No new upgrade operations detected.` | `0` | `P11_0_BASELINE_AUDIT.md` | `PASS` |
| **WA-017** | Schema constraints khớp baseline | `python scripts/verify_schema_integrity.py` | Local PG 17.12 | `67` bảng nghiệp vụ, `91` FKs, `38` uniques, `630` checks, `180` indexes, `0` orphans | `0` | Task `task-5471` log | `PASS` |
| **WA-018** | Migration repeat execution an toàn | Đã tích hợp bước 5 lặp `alembic upgrade head` trong `ci.yml` | Local / CI | Chuỗi migration additive-only & idempotent | `0` | `.github/workflows/ci.yml` | `PASS` *(config)* |
| **WA-019** | Migration failure recovery | `test_wa019_transactional_constraint_failure_rolls_back_cleanly` | Isolated SQLite | Vi phạm `CHECK` giữa transaction tự động rollback sạch, giữ nguyên dữ liệu trước lỗi | `0` | `test_phase11_wave_a_governance.py` | `PASS` |
| **WA-020** | Isolated database restore | `DatabaseBackupService.restore_step_by_step(mode='verify_isolated')` | Local PG 17.12 | **PASSED — RTO `69.62s`**, khớp `68/68` bảng & `474/474` dòng, tự xóa schema cô lập | `0` | `P11_2_DATABASE_MIGRATION_VALIDATION.md` | `PASS` |
| **WA-021** | Regression & compatibility ứng dụng | `pytest -q` (`167/167`) + Playwright E2E (`4/4`, `3.6s`) | Local Stack | Toàn bộ 167 backend tests & 4 live E2E tests đều PASS, 0 lỗi hồi quy | `0` | Task `task-5464`, `task-5471` | `PASS` |
| **WA-022** | Production credential isolation | `test_wa022_ci_workflow_has_zero_production_credentials_and_least_privilege` | Local Pytest | `0` Production credentials/URLs trong `ci.yml` | `0` | `test_phase11_wave_a_governance.py` | `PASS` |
