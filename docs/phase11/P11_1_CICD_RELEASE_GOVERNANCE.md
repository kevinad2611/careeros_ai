# P11.1 — BÁO CÁO TRIỂN KHAI CI/CD & QUẢN TRỊ PHÁT HÀNH (WAVE A)

**Task ID:** `P11.1` (`P11.1.1` → `P11.1.6`)  
**Nhánh triển khai:** `phase11/wave-a-ci-db-hardening`  
**Ngày thực hiện:** 2026-12-18  
**Trạng thái tổng thể:** `PASS` (phần mã nguồn & workflow) · `BLOCKED` (chỉ riêng `P11.1.6` GitHub Web Admin Settings)

---

## 1. Danh sách File Đã Kiểm tra & Thay đổi

| File | Hành động | Lý do thay đổi |
|---|---|---|
| `.github/workflows/ci.yml` | **Sửa đổi** | Thêm `workflow_call`, `permissions: contents: read`, `concurrency`, `timeout-minutes`, đổi `npm ci \|\| npm install` → `npm ci` nghiêm ngặt, thêm job `db-migration-ci` (`postgres:17-alpine`) và job `security-ci` (`gitleaks`, `pip-audit`, `npm audit`). |
| `.github/workflows/deploy.yml` | **Sửa đổi** | Thêm `Gate 1 (uses: ./.github/workflows/ci.yml)` buộc CI + DB + Security PASS trước khi build; thêm `concurrency: production-deploy (cancel-in-progress: false)`; ghi nhận & deploy bằng **immutable image digest (`@sha256:...`)**; thêm **Trivy container scan**; tách `Gate 3 (Staging)` và `Gate 4 (Production Approval)` + chụp backup trước migration + auto-rollback **chỉ ứng dụng**. |
| `.github/dependabot.yml` | **Tạo mới** | Tự động theo dõi lỗ hổng hàng tuần cho `pip`, `npm`, `docker` (backend/frontend), và `github-actions` (gom nhóm minor/patch, không tự nâng major). |
| `frontend/Dockerfile` | **Sửa đổi** | Đổi `COPY package.json package-lock.json*` + `RUN npm ci \|\| npm install` → `COPY package.json package-lock.json ./` + `RUN npm ci`. |
| `infra/scripts/rollback_release.sh` | **Sửa đổi** | Chặn cứng cờ `--downgrade-db` (`exit 1 [BLOCKED]`), chỉ cho phép rollback application containers theo image tag/digest ổn định. |

---

## 2. Chi tiết Nghiệm thu từng Sub-task (`P11.1.1` → `P11.1.6`)

| Sub-task | Kết quả | Bằng chứng kiểm chứng |
|---|---|---|
| **P11.1.1 — Kiểm toán CI Workflow** | `PASS` | `test_wa003_no_npm_install_fallback_in_ci_or_dockerfile` PASS; `tsc --noEmit` (0), `npm run lint` (0), `ruff check .` (0), `pytest -q` (`167/167`). |
| **P11.1.2 — Tăng cường bảo mật GitHub Actions** | `PASS` | Least-privilege `permissions: contents: read` ở top-level; `packages: write` chỉ cấp riêng cho job `build-and-push`; không dùng `pull_request_target`; không nhúng untrusted input vào shell; `test_wa022_ci_workflow_has_zero_production_credentials_and_least_privilege` PASS. |
| **P11.1.3 — Quét bí mật Repository** | `PASS` | Tích hợp `gitleaks/gitleaks-action@v2` (`fetch-depth: 0`) trong `security-ci`; quét cục bộ `git grep` & `git ls-files` xác nhận `0` secret/key rò rỉ (`WA-009`). |
| **P11.1.4 — Kiểm toán bảo mật Dependencies** | `PASS` | Tích hợp `pip-audit`, `npm audit --omit=dev --audit-level=critical`, `aquasecurity/trivy-action@0.28.0`, và `.github/dependabot.yml`. Kết quả `npm audit` cục bộ đã được phân loại đầy đủ trong `P11_WAVE_A_SECURITY_FINDINGS.md`. |
| **P11.1.5 — Tăng cường Release Workflow** | `PASS` | `deploy.yml` gọi reusable `ci.yml` (`needs: [verify-release-gate]`), có `concurrency`, xuất `backend_digest` / `frontend_digest`, tách Staging & Production (`test_wa011_wa012_release_workflow_gates_ci_concurrency_and_immutable_digests` PASS). |
| **P11.1.6 — Branch Protection & Environment Governance** | **`BLOCKED`** | Máy local không có quyền quản trị GitHub Repository Settings (`gh` CLI chưa cài, API trả `403`). Cần Repository Administrator bật thủ công theo Runbook bên dưới. |

---

## 3. Runbook Bắt buộc cho Repository Administrator (Mở khóa `P11.1.6`)

1. **GitHub → Settings → Branches → Add branch protection rule (`main`):**
   - Bật **Require a pull request before merging** (tối thiểu `1` approving review, bật **Dismiss stale pull request approvals** & **Require conversation resolution**).
   - Bật **Require status checks to pass before merging** và chọn bắt buộc cả 4 job:
     - `Frontend (Next.js 15 Typecheck, Lint, Build)`
     - `Backend (FastAPI Ruff, Pytest, Alembic Heads)`
     - `Database (PostgreSQL 17 Migration & Schema Integrity)`
     - `Security (Secret Scan & Dependency Audit)`
   - Bật **Do not allow bypassing the above settings**, tắt **Allow force pushes**, tắt **Allow deletions**.
2. **GitHub → Settings → Environments → `production`:**
   - Bật **Required reviewers** (chọn người phê duyệt độc lập, bật **Prevent self-review** nếu gói GitHub hỗ trợ).
   - Đặt **Deployment branches and tags** chỉ cho phép tags khớp mẫu `v*`.
   - Nạp Secrets (`HETZNER_HOST`, `HETZNER_USER`, `HETZNER_SSH_KEY`) **chỉ trong Environment `production`** (tuyệt đối không đặt ở Repository-level Secrets cho PR).
3. **Bằng chứng cần thu thập để đóng `P11.1.6`:** Ảnh chụp màn hình cấu hình Branch Protection `main`, cấu hình Environment `production`, và 1 lượt chạy thực tế trên PR `phase11/wave-a-ci-db-hardening` chứng minh cả 4 status checks PASS.

---

## 4. Phương án Rollback P11.1
- Vì toàn bộ thay đổi nằm trên nhánh riêng `phase11/wave-a-ci-db-hardening` chưa merge vào `main`, chỉ cần đóng PR hoặc `git revert` commit trên nhánh là hoàn nguyên 100% mà không ảnh hưởng `main` hay tag `v2.0.0-rc2`.
