# BÁO CÁO RÀ SOÁT GITHUB REPOSITORY & CI/CD — CAREEROS AI

**Dự án:** CareerOS AI  
**Repository:** `https://github.com/kevinad2611/careeros_ai.git`  
**Ngày rà soát:** 2026-12-18  
**Commit HEAD hiện tại:** `0f1d3f1` (`main` ↔ `origin/main` đồng bộ 100%, tag `v2.0.0-rc2`)  
**Phạm vi:** Trạng thái Git, nhánh & lịch sử commit, vệ sinh bảo mật (Secrets Hygiene), quy trình CI/CD (`.github/workflows/*`), bản đồ mã nguồn Graphify, và kết quả khắc phục sau kiểm toán.

---

## 1. Tổng quan Trạng thái Repository

| Thuộc tính | Kết quả kiểm chứng thực tế |
|---|---|
| **Remote `origin`** | `https://github.com/kevinad2611/careeros_ai.git` |
| **Nhánh hiện tại** | `main` (duy nhất 1 nhánh, khớp hoàn toàn với `origin/main`) |
| **Commit HEAD** | `0f1d3f1` — `feat(career-context): unify user Occupation L4, level & career context across all 9 app modules` |
| **Tổng số commits** | **21 commits** *(trước commit sửa lỗi Profile/Resume mới nhất)* |
| **Tổng số file đang theo dõi** | **683 files** |
| **Release Tags** | **1 tag:** `v2.0.0-rc2` (`origin/v2.0.0-rc2`) |
| **Working Tree** | **Sạch 100%** (`0` file modified / untracked; `Screenshot *.png` đã được thêm vào `.gitignore`) |
| **Bản đồ mã nguồn (Graphify)** | **6,841 nodes · 19,025 edges · 290 communities** (`graphify-out/GRAPH_REPORT.md`, `graph.html`, `graph.json`) |
| **Truy vấn GitHub REST API / `gh` CLI** | Máy local chưa cài `gh` CLI; gọi API không xác thực trả về `403 Forbidden` (do giới hạn rate-limit/quyền riêng tư) → **chưa truy xuất trực tiếp lịch sử chạy Actions trên web GitHub**, toàn bộ phân tích CI/CD dưới đây dựa trên mã nguồn workflow thực tế. |

### 10 Commit gần nhất trên `main`
1. `c492939` — `feat(backup): add Control Panel DB Backup & Step-by-Step Restore (AES-256-GCM, 23:55 schedule, 2-month retention)`
2. `52e3af0` *(tag: `v2.0.0-rc2`)* — `ci(github): gate deploy.yml on v* tags, fix npm cache lockfile, ignore local screenshots & add audit report`
3. `ecd871a` — `docs(wave4): update enterprise acceptance report with live payOS verification & graphify map`
4. `2338d43` — `feat(v2.0): cross-industry career domain, dynamic payment gateways (payOS/SePay) & control panel`
5. `cdbec33` — `feat(phase10): complete Enterprise Phase 10 security, payment, bilingual, FinOps, revenue analytics & release gate`
6. `6eec20a` — `fix(ci): fallback to static taxonomy when DB unavailable & mock get_db in unit test`
7. `57c086a` — `feat(taxonomy): add P9.10 Master Data CRUD (/admin/taxonomy), 1-click app search & sync 6 v1.2-CP docs`
8. `699c66b` — `feat(control-panel): deliver CareerOS AI v1.2 (RBAC, Plan Catalog, Vietcombank P0, Bilingual Engine)`
9. `4515fd8` — `feat(resume): add 4-step workflow, persist JD match history, sync rewrites to profile, and sync docs (P8.12-P8.13)`
10. `3087295` — `feat(profile): implement 5-step guided wizard with strict locking and fix linkedin sync (P8.10-P8.11)`

---

## 2. Kiểm toán Bảo mật & Vệ sinh Kho mã nguồn (Security & Hygiene)

| Hạng mục kiểm tra | Trạng thái | Bằng chứng |
|---|---|---|
| **File `.env` / Private Keys / Backup Vault bị theo dõi** | **ĐẠT (AN TOÀN)** | `git ls-files` chỉ có `.env.production.example`; toàn bộ `.env`, `backend/.env`, `.env.production`, `*.pem`, `*.key`, và `infra/data/backups/pg_vault/` (chứa file sao lưu mã hóa AES-256-GCM) đều bị chặn bởi `.gitignore`. |
| **Quét lộ khóa bí mật (`PAYOS_*`, `sk-*`, `ghp_*`)** | **ĐẠT (0 RÒ RỈ)** | `git grep` trên toàn bộ 673 file mã nguồn trả về **0 kết quả khớp** (`SCAN_EXIT: 1`). |
| **Dung lượng file lớn nhất trong Repo** | **NHẸ / ỔN ĐỊNH** | File lớn nhất là `.agents/skills/ui-ux-pro-max/data/phosphor-icons-upstream.json` (`804.6 KB`), tiếp theo là `google-fonts.csv` (`729.7 KB`), `google-font-licenses.json` (`423 KB`), `docs/CAREEROS_CP_v1.2_MASTER_CONSOLIDATED.md` (`270 KB`), `frontend/package-lock.json` (`220.4 KB`). Không có file binary nặng (> 5 MB). |
| **File rác trong Working Tree** | **ĐÃ DỌN SẠCH** | Đã thêm quy tắc `Screenshot *.png` vào `.gitignore` (`git status` sạch 100%). |

---

## 3. Rà soát Chi tiết GitHub Actions CI/CD

Repository hiện có 2 workflow tại `.github/workflows/`:
1. **`.github/workflows/ci.yml`** (`66` dòng) — Chạy trên `push` & `pull_request` vào `main`:
   - `frontend-ci`: Node 22 (cache theo `frontend/package-lock.json`) → `npm ci || npm install` → `npx tsc --noEmit` → `npm run lint` → `npm run build`.
   - `backend-ci`: Python 3.12 → `pip install -e ".[dev]"` → `ruff check .` → `pytest` → `alembic heads`.
2. **`.github/workflows/deploy.yml`** (`114` dòng) — Chỉ kích hoạt trên **release tags `v*`** và **`workflow_dispatch`** *(đã khóa không tự deploy trên push thường vào `main`)*:
   - `build-and-push`: Build Docker images `backend` & `frontend`, push lên GHCR (`ghcr.io/<repo>/{backend,frontend}:<sha>` & `:latest`).
   - `deploy-hetzner`: Kiểm tra `HETZNER_HOST`, `HETZNER_USER`, `HETZNER_SSH_KEY` (tự động bỏ qua an toàn nếu chưa cấu hình), chạy `alembic upgrade head`, `bootstrap_admin`, rolling update và tự động `rollback_release.sh` nếu `/api/v1/health` lỗi.

---

## 4. Danh sách Phát hiện & Trạng thái Xử lý

| Mã | Mức độ | Vị trí | Mô tả phát hiện | Trạng thái & Kết quả xử lý |
|---|---|---|---|---|
| **GH-01** | **Trung bình (P1)** | `.github/workflows/deploy.yml` (dòng 3–6) | `deploy.yml` tự kích hoạt Build Docker & Deploy Production trên mọi `push` vào `main`, không chờ `ci.yml` PASS. | **ĐÃ XỬ LÝ** — Đổi trigger sang chỉ chạy khi gắn tag release (`v*`) hoặc kích hoạt thủ công (`workflow_dispatch`). |
| **GH-02** | **Thấp (P2)** | `.github/workflows/ci.yml` (dòng 25) | `cache-dependency-path` trỏ tới `frontend/package.json` thay vì `frontend/package-lock.json`. | **ĐÃ XỬ LÝ** — Đổi `cache-dependency-path` sang `frontend/package-lock.json`. |
| **GH-03** | **Thấp (P2)** | `.github/workflows/ci.yml` (dòng 65–66) | `backend-ci` hiện mới chạy `alembic heads` mà chưa chạy `alembic upgrade head` + `alembic check` trên PostgreSQL thật trong CI. | **ĐỂ MỞ (Tùy chọn giai đoạn Scale)** — Có thể bổ sung service container `postgres:16` sau này. |
| **GH-04** | **Thấp (P2)** | Git Tags & Branch Protection | Chưa có Release Tag (`0 tags`) và mọi commit đang push trực tiếp lên `main`. | **ĐÃ XỬ LÝ (Tag)** — Đã gắn tag release **`v2.0.0-rc2`** và đẩy lên `origin`. *(Khuyến nghị bật thêm Branch Protection trên GitHub Web Settings cho nhánh `main`.)* |
| **GH-05** | **Thông tin (P3)** | `.gitignore` / Thư mục gốc | Còn 1 file ảnh tạm `Screenshot 2026-12-17 102047.png` chưa theo dõi. | **ĐÃ XỬ LÝ** — Bổ sung quy tắc `Screenshot *.png` vào `.gitignore` (working tree sạch 100%). |

---

## 5. Kết luận

- **An toàn mã nguồn, bí mật & CI/CD:** **ĐẠT** — `0` file `.env` thật, `0` secret bị rò rỉ, đã xử lý xong **GH-01**, **GH-02**, **GH-04**, **GH-05**, nhánh `main` đồng bộ sạch tại `52e3af0` và đã gắn tag release **`v2.0.0-rc2`**.
- **Việc kiểm tra thủ công còn lại trên giao diện web GitHub:**
  1. Bật **Branch Protection** cho nhánh `main` (yêu cầu `CI` PASS trước khi merge) và **Required Reviewers** cho Environment `production` trong GitHub Repository Settings.
  2. Kiểm tra tab **Actions** (`https://github.com/kevinad2611/careeros_ai/actions`) để xác nhận lần chạy `CI` của `52e3af0` và lượt build Docker của tag `v2.0.0-rc2` đều xanh.
