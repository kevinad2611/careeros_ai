# CAREEROS AI — BÁO CÁO TỔNG HỢP PHASE 11 (WAVE A + WAVE B + WAVE C) & MASTER CHECKLIST

**Dự án:** CareerOS AI  
**Repository:** `https://github.com/kevinad2611/careeros_ai.git`  
**Ngày tổng hợp:** 2026-12-18  
**Baseline tham chiếu:** Tag `v2.0.0-rc2` (`52e3af0243224a669f468559298f1f10718b045b`) · `main` (`9708d45` → hợp nhất toàn bộ Phase 11)  
**Trạng thái Tầng Phần mềm / DB / Payment Logic:** **`PASS 100%`** (`171/171` pytest · `36/36` Next.js build · `4/4` Playwright E2E · `5/5` Chrome Live QA · `67` bảng / `0` drift · DB DR B3 `RTO 69.62s` · HMAC-SHA256 & 10x/20x Idempotency PASS)  
**Trạng thái Cổng Production Thương mại:** **`NO-GO (BLOCKED)`** *(chỉ còn các bước quản trị GitHub Web, cấp phát VPS/TLS và giao dịch thật có phê duyệt ở cuối Checklist)*

---

## PHẦN 1. TỔNG QUAN KẾT QUẢ 3 WAVE CỦA PHASE 11

### 1.1. Wave A — Kiểm soát CI/CD, Quản trị Phát hành & Toàn vẹn Database (`P11.0` + `P11.1` + `P11.2`)
- **Kiểm toán Baseline (`P11.0`):** Xác minh chính xác tag `v2.0.0-rc2 = 52e3af0`, `main = 9708d45` (+4 commit hợp lệ: Backup/Restore AES-256-GCM, Unified Career Context, Profile/Resume QA), **67 bảng nghiệp vụ** (`68` bảng tính cả `alembic_version`), **91 Foreign Keys**, **38 Unique Constraints**, **630 Check Constraints**, **180 Indexes**, **0 Schema Drift**, **0 bản ghi mồ côi**.
- **Cứng hóa CI/CD (`P11.1`):**
  - `.github/workflows/ci.yml`: Chuyển sang reusable workflow (`workflow_call`), `permissions: contents: read`, `timeout-minutes`, `concurrency`, bỏ `npm ci || npm install` → `npm ci` nghiêm ngặt; bổ sung job **`db-migration-ci`** (`postgres:17-alpine`) và job **`security-ci`** (`gitleaks`, `pip-audit`, `npm audit --omit=dev --audit-level=critical`).
  - `.github/workflows/deploy.yml`: Buộc chạy `Gate 1 (uses: ./.github/workflows/ci.yml)` trước khi build; thêm `concurrency: production-deploy (cancel-in-progress: false)`; xuất và triển khai bằng **immutable image digests (`@sha256:...`)**; quét **Trivy**; tách `Gate 3 (Staging)` và `Gate 4 (Production Approval)`; chụp backup trước migration; auto-rollback chỉ ứng dụng.
  - `.github/dependabot.yml`: Giám sát lỗ hổng hàng tuần cho `pip`, `npm`, `docker`, `github-actions`.
  - `frontend/Dockerfile`: Đổi sang `RUN npm ci` nghiêm ngặt.
  - `infra/scripts/rollback_release.sh`: Chặn cứng cờ `--downgrade-db` (`exit 1 [BLOCKED]`), tách biệt tuyệt đối **Application Rollback** khỏi **Database Recovery**.
- **Toàn vẹn Database (`P11.2`):**
  - `backend/scripts/verify_schema_integrity.py`: Kiểm chứng read-only revision `021_career_governance_reviews`, số bảng, FKs, uniques, checks, indexes và `0` bản ghi mồ côi (`[PASS]`).
  - `backend/tests/unit/test_phase11_wave_a_governance.py`: 6 test tự động kiểm chứng CI/CD, isolation (`0` Production credentials trong CI), chuỗi `018 → 019 → 020 → 021` đơn nhánh, rollback giao dịch khi lỗi constraint (`WA-019`) và chặn `--downgrade-db`.

### 1.2. Wave B — Hạ tầng Production, Bảo mật Vận hành & Khôi phục Thảm họa (`P11.3` + `P11.4`)
- **Kiểm toán Hạ tầng (`P11.B0`):** Rà soát toàn bộ `infra/` và phát hiện 5 nhóm khoảng trống cần áp dụng khi lên VPS (đã lập Change Request đầy đủ):
  1. `infra/docker-compose.prod.yml`: Nâng `postgres:16-alpine` → `17`, thêm `celery_beat` (chạy lịch backup `23:55`), thêm `mem_limit`/`cpus`, `log rotation`, healthchecks và pull bằng immutable digest.
  2. `infra/nginx/careeros.conf`: Bổ sung block `443 ssl http2` + redirect `80 → 443`, chặn public `/metrics`/`/docs`/`/openapi.json`, bổ sung location riêng cho `/api/v1/billing/webhooks/payos` & `sepay` (no-redirect, rate-limit).
  3. `infra/prometheus/alerts.yml`: Bổ sung alert Disk >80%/90%, Backup Age >26h, payOS/SePay Webhook failures, Container restarts.
- **Thiết kế & Runbook Độc lập Đã Hoàn tất (14 tài liệu `P11_B0`, `P11_3_*`, `P11_4_*`, `P11_WAVE_B_*`):**
  - Topology Modular Monolith trên 1 Linux VPS (4 vCPU / 8 GB RAM / 120 GB SSD) + Managed Supabase PostgreSQL 17 + Cloudflare R2 (tách riêng bucket Assets & Backup WORM).
  - Checklist Linux Hardening (SSH Key Ed25519, tắt Root/Password, UFW chỉ mở `22/80/443`, `chmod 600 .env.production`, `chmod 700 pg_vault`).
  - Secrets Management Register (phân loại Public/Internal/Sensitive/Critical, owner, chu kỳ rotation 90 ngày, quy trình rotation khẩn cấp, `0` secret lộ trong repo).
  - **Diễn tập Backup/Restore DR B3 tầng DB (`P11.4.4`):** Thực thi thực tế trên PostgreSQL 17.12 — Master (`68` bảng, `474` dòng) + Daily Delta (AES-256-GCM + SHA-256) + Retention 2 tháng + Step-by-Step Restore trên schema cô lập `restore_verify_6f3bc96e22` đạt **`RTO = 69.62 giây`** (1.16 phút ≪ mục tiêu 4 giờ, khớp 68/68 bảng & 474/474 dòng).

### 1.3. Wave C — Nghiệm thu Thanh toán Production, Kiểm thử Tổng thể & Go/No-Go (`P11.5` + `P11.6`)
- **Kiến trúc & Cấu hình Thanh toán (`P11.5.1`–`P11.5.2`):** Xác minh `GET /api/v1/billing/gateways` → `payos` Primary P0 (`ready=True`, `0` secret lộ); bảo toàn nguyên vẹn 4 gói (`0 / 49k / 99k / 299k`), thứ tự `payOS → SePay → Vietcombank`, và 4 cổng phụ tắt mặc định.
- **Bảo mật Webhook HMAC-SHA256 & Idempotency (`P11.5.4`–`P11.5.6`):**
  - `backend/tests/unit/test_phase11_wave_c_payment_acceptance.py` + `test_payos_payment_gateway.py`:
    - Chữ ký hợp lệ (`WC-007`) → `status='paid'`.
    - Sai/thiếu chữ ký (`WC-008`) & sửa payload (`WC-009`) → `401 PAYOS_INVALID_SIGNATURE`, `0` kích hoạt.
    - Thiếu tiền (`WC-010`) & sai `orderCode` (`WC-011`) → bị chặn, `0` kích hoạt.
    - **10x gửi trùng tuần tự (`WC-012`):** `1` lần `paid`, `9` lần `already_processed`.
    - **20x callbacks đồng thời (`WC-013`):** `1` lần `paid`, `19` lần `already_processed`, **0 double activation**.
- **Hồi quy Toàn Hệ thống (`P11.6.1`–`P11.6.2`):**
  - Backend: `ruff check .` (**0 lỗi**), `pytest -q` (**171/171 PASSED**, `30.45s`), `verify_schema_integrity.py` (**PASS**).
  - Frontend: `tsc --noEmit` (**0 lỗi**), `npm run lint` (**0 lỗi**), `next build` (**36/36 trang PASS**), Playwright E2E (**4/4 PASSED**, `3.6s`), Chrome Live QA `/profile` & `/resume` (**5/5 PASS**).
- **Bảo mật Dependencies (`P11.1.4` / `P11.6.3`):** `0` Critical, `0` exposed secrets; `2 High` `npm audit` (`postcss` nội bộ `next@15.5.29`, `zod <4.6.6` — đều cần breaking major upgrade) đã đánh giá khả năng khai thác thấp và chấp nhận rủi ro có kiểm soát (deferred).

---

## PHẦN 2. DANH MỤC 38 TÀI LIỆU CHI TIẾT TRONG `docs/phase11/`

- **Wave A (8 files):** `P11_0_BASELINE_AUDIT.md`, `P11_1_CICD_RELEASE_GOVERNANCE.md`, `P11_2_DATABASE_MIGRATION_VALIDATION.md`, `P11_WAVE_A_SECURITY_FINDINGS.md`, `P11_WAVE_A_TEST_REPORT.md`, `P11_WAVE_A_EVIDENCE_INDEX.md`, `P11_WAVE_A_ARCHITECTURE_DECISIONS.md`, `P11_WAVE_A_ACCEPTANCE_REPORT.md`.
- **Wave B (14 files):** `P11_B0_INFRASTRUCTURE_BASELINE_AUDIT.md`, `P11_3_PRODUCTION_INFRASTRUCTURE_DESIGN.md`, `P11_3_LINUX_SECURITY_HARDENING.md`, `P11_3_DOCKER_DEPLOYMENT_VALIDATION.md`, `P11_3_NETWORK_TLS_SECURITY_REPORT.md`, `P11_3_SECRETS_MANAGEMENT_REGISTER.md`, `P11_3_OBSERVABILITY_AND_ALERTING.md`, `P11_4_BACKUP_STRATEGY.md`, `P11_4_DR_REHEARSAL_B3_REPORT.md`, `P11_4_APPLICATION_ROLLBACK_RUNBOOK.md`, `P11_WAVE_B_TEST_REPORT.md`, `P11_WAVE_B_EVIDENCE_INDEX.md`, `P11_WAVE_B_RISK_REGISTER.md`, `P11_WAVE_B_ACCEPTANCE_REPORT.md`.
- **Wave C (16 files):** `P11_C0_WAVE_C_ENTRY_AUDIT.md`, `P11_5_PAYMENT_ARCHITECTURE_AUDIT.md`, `P11_5_PAYOS_PRODUCTION_CONFIGURATION.md`, `P11_5_WEBHOOK_SECURITY_VALIDATION.md`, `P11_5_PAYMENT_IDEMPOTENCY_TEST.md`, `P11_5_SUBSCRIPTION_QUOTA_INTEGRITY.md`, `P11_5_REAL_TRANSACTION_ACCEPTANCE.md`, `P11_5_FINANCE_RECONCILIATION.md`, `P11_6_FULL_REGRESSION_REPORT.md`, `P11_6_SECURITY_ACCEPTANCE.md`, `P11_6_OPERATIONAL_ACCEPTANCE.md`, `P11_6_PRODUCTION_RELEASE_RUNBOOK.md`, `P11_WAVE_C_TEST_REPORT.md`, `P11_WAVE_C_EVIDENCE_INDEX.md`, `P11_FINAL_GO_NO_GO.md`, `P11_PHASE11_FINAL_ACCEPTANCE_REPORT.md`.

---

## PHẦN 3. MASTER CHECKLIST PHASE 11 (ĐÃ HOÀN THÀNH `[x]` Ở TRÊN · CHƯA HOÀN THÀNH `[ ]` Ở CUỐI)

### A. Các hạng mục ĐÃ HOÀN THÀNH (`[x]`)

#### Wave A — CI/CD, Release Governance & Database Integrity
- [x] **P11.0.1** Xác minh Git baseline (`v2.0.0-rc2` = `52e3af0`, `main` = `9708d45`, `0` lịch sử bị viết lại).
- [x] **P11.0.2** Kiểm toán toàn bộ cấu trúc repository, Dockerfiles, Alembic, `infra/`, `.github/workflows/`.
- [x] **P11.0.3** Lập Gap Analysis và xuất `P11_0_BASELINE_AUDIT.md`.
- [x] **P11.1.1** Loại bỏ fallback `npm ci || npm install` trong `.github/workflows/ci.yml` và `frontend/Dockerfile` → dùng `npm ci` nghiêm ngặt.
- [x] **P11.1.2** Áp dụng least-privilege (`permissions: contents: read`), `timeout-minutes` và `concurrency` trên GitHub Actions.
- [x] **P11.1.3** Tích hợp `gitleaks/gitleaks-action@v2` (`fetch-depth: 0`) vào `ci.yml` và quét cục bộ xác nhận `0` secret rò rỉ (`WA-009`).
- [x] **P11.1.4** Tích hợp `pip-audit`, `npm audit`, `trivy-action`, `.github/dependabot.yml` và đánh giá rủi ro `2 High` `npm audit` (deferred breaking majors).
- [x] **P11.1.5** Cứng hóa `.github/workflows/deploy.yml`: bắt buộc gọi reusable `ci.yml` trước khi build, `concurrency: production-deploy`, xuất immutable `@sha256:` digests, tách Staging & Production.
- [x] **P11.2.1** Xác minh chuỗi migration tuyến tính `018 → 019 → 020 → 021_career_governance_reviews` đơn nhánh, không có `022_organization_foundation`.
- [x] **P11.2.2** Tích hợp job `db-migration-ci` dùng `postgres:17-alpine` cách ly (`alembic heads`, `upgrade head`, `current`, `check`, repeat `upgrade head`, `verify_schema_integrity.py`).
- [x] **P11.2.3** Xây dựng và chạy `backend/scripts/verify_schema_integrity.py` trên PG 17.12 (`67` bảng, `91` FKs, `38` uniques, `630` checks, `180` indexes, `0` drift, `0` orphans).
- [x] **P11.2.5** Kiểm thử transactional rollback khi lỗi constraint (`test_wa019_transactional_constraint_failure_rolls_back_cleanly`).
- [x] **P11.2.6** Tách biệt Application Rollback khỏi Database Recovery; khóa cứng `--downgrade-db` trong `infra/scripts/rollback_release.sh`.
- [x] Hoàn thiện đủ 8 báo cáo nghiệm thu Wave A trong `docs/phase11/`.

#### Wave B — Kiểm toán Hạ tầng, Thiết kế Bảo mật & Diễn tập DR Tầng DB
- [x] **P11.B0** Xác minh Wave A Gate & kiểm toán read-only toàn bộ `infra/` (`docker-compose.prod.yml`, `nginx/careeros.conf`, `alerts.yml`, `rehearse_dr_isolated.sh`).
- [x] **P11.3.1** Hoàn thiện thiết kế kiến trúc triển khai Production, Topology & Capacity Planning.
- [x] **P11.3.2** Hoàn thiện đặc tả & checklist Linux Server Hardening (SSH Key, UFW, Fail2ban, `chmod 600/700`).
- [x] **P11.3.3** Kiểm toán Dockerfiles (non-root, `npm ci`) và lập Change Request cứng hóa `docker-compose.prod.yml` (`postgres:17`, `celery_beat`, limits, log rotation).
- [x] **P11.3.4** Kiểm toán Nginx và lập Change Request HTTPS TLS 1.3, chặn `/metrics`/`/docs`, cấu hình route webhook payOS/SePay.
- [x] **P11.3.5** Hoàn thiện Secrets Management Register (phân loại, owner, rotation 90 ngày, `0` giá trị bí mật trong tài liệu/repo).
- [x] **P11.3.6** Kiểm toán 10 alert rules Prometheus hiện có và lập Change Request bổ sung 4 alert rules (Disk, Backup Age, Webhook Failures, Restarts).
- [x] **P11.4.1–P11.4.3** Hoàn thiện chiến lược sao lưu đa tầng (PostgreSQL Master ngày 01 + Daily Delta 23:55, AES-256-GCM + SHA-256, Retention 2 tháng, Local Vault + Cloudflare R2 WORM).
- [x] **P11.4.4 (DB Layer)** Chạy diễn tập Restore cô lập trên PostgreSQL 17.12 (`verify_isolated`) đạt **`RTO = 69.62s`** (khớp `68/68` bảng, `474/474` dòng).
- [x] Hoàn thiện đủ 14 tài liệu Wave B & Sổ đăng ký Rủi ro (`RB-01..RB-06`).

#### Wave C — Bảo mật Thanh toán, Idempotency & Hồi quy Toàn Hệ thống
- [x] **P11.C0** Kiểm toán đầu vào Wave C và xác minh điều kiện cổng.
- [x] **P11.5.1** Kiểm toán Payment Architecture Map, Transaction State Machine & ranh giới DB transaction (bảo toàn 4 gói `0/49k/99k/299k` & thứ tự `payOS → SePay → VCB`).
- [x] **P11.5.2** Xác minh `GET /api/v1/billing/gateways` (`payos` Primary P0, `ready=True`, `0` secret lộ) & live API `Gateway #37246` (tạo + hủy link VietQR `CODE: 00`).
- [x] **P11.5.4** Kiểm thử xác thực chữ ký HMAC-SHA256 (`WC-007..WC-011`: hợp lệ, sai/thiếu chữ ký `401`, sửa payload `401`, thiếu tiền bị chặn, sai `orderCode` không kích hoạt).
- [x] **P11.5.5** Kiểm thử Payment Idempotency: **10x gửi trùng tuần tự (`WC-012`)** và **20x callbacks đồng thời (`WC-013`)** — duy nhất `1` lần kích hoạt, `0` double activation.
- [x] **P11.5.6** Xác minh toàn vẹn liên kết `Order → Payment → Subscription → Quota Ledger → AdminAuditEvent` (`WC-014..WC-016`).
- [x] **P11.6.1–P11.6.2** Chạy hồi quy toàn hệ thống đạt 100%: `ruff` **0 lỗi**, `pytest` **171/171 PASSED (`30.45s`)**, `tsc`/`lint` **0 lỗi**, `next build` **36/36 trang PASS**, Playwright E2E **4/4 PASSED (`3.6s`)**, Chrome Live QA **5/5 PASS**.
- [x] **P11.6.3 (App Security)** Xác minh RBAC 6 vai trò / 21 quyền, Step-Up MFA `aal2`, Maker-Checker 2 lớp, `0` secret rò rỉ.
- [x] Hoàn thiện đủ 16 tài liệu Wave C, Production Release Runbook và Quyết định Go/No-Go trung thực (`NO-GO / BLOCKED`).

---

### B. Các hạng mục CHƯA HOÀN THÀNH / CẦN MỞ KHÓA ĐỂ GO-LIVE PRODUCTION (`[ ]`)

#### 1. Mở khóa Wave A (`Owner: Repository Administrator`)
- [ ] **P11.1.6 (`WA-012`)** Bật **Branch Protection** cho nhánh `main` trên GitHub Settings (yêu cầu PR + 1 independent reviewer + bắt buộc 4 status checks `frontend-ci`, `backend-ci`, `db-migration-ci`, `security-ci`, cấm force-push).
- [ ] **P11.1.6 (`WA-012`)** Bật **Required Reviewers** (và Prevent Self-Review) trên GitHub Environment `production`, chỉ cho phép deploy từ tags `v*`.
- [ ] **WA-013 & WA-014** Kiểm tra lượt chạy thực tế trên GitHub Actions Runner (`postgres:17-alpine`, `gitleaks`, `pip-audit`, `npm audit`) đạt xanh 4/4 jobs và lưu link log.

#### 2. Mở khóa Wave B — Hạ tầng Linux VPS, TLS & Diễn tập Vận hành (`Owner: DevOps / SRE`)
- [ ] **P11.3.1 (`WB-003..005`)** Cấp phát Linux VPS Staging/Production (Ubuntu 24.04 LTS, đề xuất 4 vCPU / 8 GB RAM / 120 GB SSD) và áp dụng **Linux Hardening** (SSH Key Ed25519, tắt root/password, UFW chỉ mở `22/80/443`, `chmod 600 .env.production`, `chmod 700 pg_vault`).
- [ ] **P11.3.3 (`WB-006..010`)** Áp dụng Change Request cho `infra/docker-compose.prod.yml` (`postgres:17`, `celery_beat`, `mem_limit`, log rotation, healthchecks, immutable digests) và kiểm thử restart container trên VPS.
- [ ] **P11.3.4 (`WB-011..013`)** Trỏ DNS tên miền Production, áp dụng Change Request `infra/nginx/careeros.conf` (HTTPS TLS 1.3 Let's Encrypt auto-renewal, chặn `/metrics`/`/docs`, cấu hình route webhook `/api/v1/billing/webhooks/payos`).
- [ ] **P11.3.5** Nạp đầy đủ Production Secrets vào `/opt/careeros/.env.production` (`chmod 600`) và GitHub Environment `production` (`HETZNER_HOST`, `HETZNER_USER`, `HETZNER_SSH_KEY`), lưu dự phòng `BACKUP_ENCRYPTION_KEY` offline.
- [ ] **P11.3.6 (`WB-018..019`)** Bổ sung 4 Prometheus alert rules (Disk >80%/90%, Backup Age >26h, Webhook Failures, Restarts), cấu hình Alertmanager và chạy **Controlled Alert Simulation** trên Staging.
- [ ] **P11.4.4 (`WC-027`)** Chạy diễn tập bash `infra/scripts/rehearse_dr_isolated.sh` trên Linux VPS + khởi động container ứng dụng smoke test để đo End-to-End RTO/RPO.
- [ ] **P11.4 (`WB-026` / `WC-028`)** Diễn tập `infra/scripts/rollback_release.sh` trên Staging Docker (deploy digest mới → rollback digest cũ → verify `/api/v1/health` & dữ liệu).

#### 3. Mở khóa Wave C — Nghiệm thu Thanh toán Thật & Phê duyệt Thương mại (`Owner: Finance / Security / PO / SRE`)
- [ ] **P11.5.3 (`WC-005..006`)** Đăng ký Production HTTPS Webhook URL (`https://<domain>/api/v1/billing/webhooks/payos`) trên `my.payos.vn` (`Gateway #37246`) và lưu bằng chứng `200 OK`.
- [ ] **P11.5.7 (`WC-017`)** Thực hiện **1 giao dịch tiền thật** (`2.000–49.000 VNĐ`) có phê duyệt trước của Finance/PO/SRE và xác minh webhook kích hoạt gói tự động đúng 1 lần.
- [ ] **P11.5.7b (`WC-018`)** Finance đối chiếu sao kê ngân hàng/payOS của giao dịch thật với bảng `payments` & `admin_audit_events` và ký nghiệm thu.
- [ ] **P11.6 / Section 7 (`WC-029`)** Thu thập đủ 5 chữ ký phê duyệt Production Go-Live (**Product Owner**, **Repo Admin/DevOps**, **SRE**, **Security**, **Finance**) trên `P11_FINAL_GO_NO_GO.md` trước khi gắn tag phát hành thương mại chính thức.
