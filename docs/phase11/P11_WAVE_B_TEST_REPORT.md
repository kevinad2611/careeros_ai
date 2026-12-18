# P11 WAVE B — BÁO CÁO KIỂM THỬ (MA TRẬN WB-001..WB-028 & DR-01..DR-12)

**Ngày kiểm thử:** 2026-12-18  
**Nguyên tắc:** 100% trung thực. Vì Wave A đang `BLOCKED` và chưa có Linux VPS / Docker Engine / Domain Production được cấp phát, toàn bộ các bài kiểm thử phụ thuộc VPS/Docker/DNS/TLS được đánh dấu **`BLOCKED`** (tuyệt đối không giả lập thành `PASS`).

---

## 1. Ma trận Kiểm thử Wave B (`WB-001` → `WB-028`)

| Test ID | Nội dung | Môi trường | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|
| **WB-001** | Wave A Gate | Repo / GitHub | Wave A hiện `BLOCKED` (`P11.1.6` + PR runner) | **`BLOCKED`** |
| **WB-002** | Infrastructure inventory | Read-only repo audit | Đã kiểm kê đầy đủ toàn bộ `infra/` & gaps trong `P11_B0_INFRASTRUCTURE_BASELINE_AUDIT.md` | `PASS` |
| **WB-003** | Linux security audit | Chưa có Linux VPS | Đã lập Checklist & Change Request (`P11_3_LINUX_SECURITY_HARDENING.md`) | **`BLOCKED`** |
| **WB-004** | SSH access control | Chưa có Linux VPS | Chưa có máy chủ để chạy negative test SSH | **`BLOCKED`** |
| **WB-005** | Firewall validation | Chưa có Linux VPS | Chưa có máy chủ để chạy `ufw`/`nmap` | **`BLOCKED`** |
| **WB-006** | Docker image security | Local / GH Actions | Dockerfiles đã kiểm toán non-root + `npm ci`; Trivy đã gắn trong `deploy.yml` (chưa chạy trên runner) | **`BLOCKED`** |
| **WB-007** | Container healthchecks | Chưa có Docker Engine | Đã kiểm toán gaps `docker-compose.prod.yml` | **`BLOCKED`** |
| **WB-008** | Container restart recovery | Chưa có Docker Engine | Chờ Staging Linux VPS | **`BLOCKED`** |
| **WB-009** | Persistent volumes | Chưa có Docker Engine | Đã kiểm toán 5 volumes trong `docker-compose.prod.yml` | **`BLOCKED`** |
| **WB-010** | Internal networking | Chưa có Docker Engine | Xác nhận 0 data port public trong `docker-compose.prod.yml` (chờ runtime test) | **`BLOCKED`** |
| **WB-011** | DNS validation | Chưa có Domain Prod | Chờ cấp phát DNS trỏ về VPS | **`BLOCKED`** |
| **WB-012** | HTTPS/TLS | Chưa có Domain/VPS | Chờ Let's Encrypt trên VPS | **`BLOCKED`** |
| **WB-013** | Certificate renewal | Chưa có Domain/VPS | Chờ `certbot renew --dry-run` trên VPS | **`BLOCKED`** |
| **WB-014** | Secrets exposure scan | Local Git | `0` exposed secrets / private keys trong 683 files & `ci.yml` (`WA-009`, `WA-022`) | `PASS` |
| **WB-015** | Application health | Local FastAPI + Next.js | `/api/v1/health = 200`, `/billing = 200`, `/admin/backups = 200`, Playwright `4/4 PASS` | `PASS` *(Local)* |
| **WB-016** | Dependency health | Local PG 17.12 | PostgreSQL 17.12 `verify_schema_integrity.py` PASS (`67` bảng, `0` drift) | `PASS` *(Local PG)* |
| **WB-017** | Celery worker health | Local / CI | Celery Beat `23:55` đã test unit (`test_celery_beat_nightly_2355_schedule_registered`), chưa chạy live worker trên VPS | **`BLOCKED`** *(VPS)* |
| **WB-018** | Monitoring dashboards | Chưa có VPS/Docker | Đã kiểm toán `infra/prometheus/` & `infra/grafana/` | **`BLOCKED`** |
| **WB-019** | Alert simulation | Chưa có VPS/Docker | Chờ chạy controlled alert simulation trên Staging | **`BLOCKED`** |
| **WB-020** | PostgreSQL backup | Local PG 17.12 | `DatabaseBackupService` tạo Master (`68` bảng, `474` dòng) & Daily Delta mã hóa AES-256-GCM thành công | `PASS` *(Local PG)* |
| **WB-021** | Backup checksum & tamper detection | Local PG 17.12 + Pytest | SHA-256 verify PASS + `test_backup_aes256_gcm_roundtrip_and_tamper_detection` PASS | `PASS` |
| **WB-022** | Isolated restore | Local PG 17.12 | `verify_isolated` PASS trên schema cô lập `restore_verify_6f3bc96e22` | `PASS` *(Local PG)* / **`BLOCKED`** *(Linux VPS B3)* |
| **WB-023** | Data reconciliation | Local PG 17.12 | Khớp **68/68 bảng, 474/474 dòng**, `alembic=021_career_governance_reviews` | `PASS` *(Local PG)* |
| **WB-024** | RPO measurement | Local / Policy | Lịch `23:55` hằng ngày (`RPO ≤ 24h`); khuyến nghị bật Supabase PITR trên Prod | `PASS` *(Design/Local)* |
| **WB-025** | RTO measurement | Local PG 17.12 | **`RTO = 69.62s`** (1.16 phút ≤ 4 giờ) ở tầng DB; cần đo thêm End-to-End RTO gồm khởi động Docker trên VPS | `PASS` *(DB Layer)* / **`BLOCKED`** *(VPS E2E)* |
| **WB-026** | Application rollback | Local Pytest | `test_p11_2_6_rollback_script_blocks_automatic_db_downgrade` PASS; chưa chạy live trên Staging Docker | **`BLOCKED`** *(Staging)* |
| **WB-027** | DR failure scenarios (`DR-01..DR-12`) | Xem bảng 2 bên dưới | `DR-02`, `DR-03`, `DR-10` PASS cục bộ; các kịch bản VPS/Docker/TLS `BLOCKED` | **`BLOCKED`** |
| **WB-028** | Production isolation | Local / Repo | 0 thao tác lên Production DB, 0 giao dịch tiền thật, 0 thay đổi DNS/Firewall Prod | `PASS` |

---

## 2. Ma trận Tình huống Sự cố DR (`DR-01` → `DR-12`)

| Test ID | Tình huống | Kết quả / Trạng thái hiện tại |
|---|---|---|
| **DR-01** | Database unavailable | Alert `CareerOSDatabaseUnavailable` đã định nghĩa trong `alerts.yml` · Chờ live test (`BLOCKED`) |
| **DR-02** | Backup bị lỗi / sửa đổi | `test_backup_aes256_gcm_roundtrip_and_tamper_detection` + kiểm tra SHA-256 từ chối file hỏng (`PASS`) |
| **DR-03** | Restore Database | Diễn tập cô lập `verify_isolated` trên PG 17.12 PASS (`RTO 69.62s`, `68/68` bảng) (`PASS` Local / `BLOCKED` VPS) |
| **DR-04** | Redis restart | Cấu hình `appendonly yes`, alert `CareerOSRedisUnavailable` đã có · Chờ test Docker Staging (`BLOCKED`) |
| **DR-05** | Celery worker failure | `task_acks_late=True`, `task_reject_on_worker_lost=True`, alert đã có · Chờ test Staging (`BLOCKED`) |
| **DR-06** | VPS unavailable | Đã có topology dựng lại từ GHCR immutable digest + Supabase PG + R2 WORM (`IMPLEMENTED` / `BLOCKED` live drill) |
| **DR-07** | Qdrant unavailable | Có thể re-embed từ PostgreSQL; chờ fault-injection test trên Staging (`BLOCKED`) |
| **DR-08** | Cloudflare R2 unavailable | App có xử lý lỗi storage; chờ fault-injection test trên Staging (`BLOCKED`) |
| **DR-09** | Secret compromise | Đã có quy trình Rotation 3 bước trong `P11_3_SECRETS_MANAGEMENT_REGISTER.md` (`IMPLEMENTED`) |
| **DR-10** | Migration failure | `test_wa019_transactional_constraint_failure_rolls_back_cleanly` PASS (`PASS`) |
| **DR-11** | Docker image failure | `rollback_release.sh` (app-only, chặn `--downgrade-db`) đã kiểm chứng unit test · Chờ test Staging (`BLOCKED`) |
| **DR-12** | TLS certificate failure | Đã đặc tả auto-renewal `certbot` + deploy-hook reload Nginx · Chờ test VPS (`BLOCKED`) |
