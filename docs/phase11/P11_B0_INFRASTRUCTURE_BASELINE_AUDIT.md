# P11.B0 — KIỂM TOÁN ĐẦU VÀO HẠ TẦNG WAVE B (READ-ONLY BASELINE AUDIT)

**Task ID:** `P11.B0` (`P11.B0.1` + `P11.B0.2`)  
**Chế độ thực thi:** Read-Only Audit (không sửa cấu hình Production, không triển khai hạ tầng)  
**Ngày kiểm toán:** 2026-12-18  
**Nhánh hiện tại:** `phase11/wave-a-ci-db-hardening` (`df900e7`) · `main` (`9708d45`) · Tag `v2.0.0-rc2` (`52e3af0`)  
**Trạng thái Wave A Gate:** **`BLOCKED`** *(chặn các hoạt động triển khai phụ thuộc Wave A theo Mục 2.1; chỉ thực hiện kiểm toán & thiết kế độc lập read-only)*

---

## 1. Xác minh Điều kiện Đầu vào Wave A (`P11.B0.1`)

| Điều kiện Wave A | Kết quả Wave A | Bằng chứng | Đánh giá |
|---|---|---|---|
| Wave A Acceptance Report | `BLOCKED` | `docs/phase11/P11_WAVE_A_ACCEPTANCE_REPORT.md` | **CHƯA GO** |
| CI Execution Evidence (GitHub Actions Runner) | `BLOCKED` (`WA-013`, `WA-014`) | PR `phase11/wave-a-ci-db-hardening` chưa mở/chạy trên runner GitHub | **CHẶN P0** |
| Branch Protection (`main`) | `BLOCKED` (`P11.1.6`) | Thiếu quyền GitHub Web Admin | **CHẶN P0** |
| Production Environment Protection | `BLOCKED` (`WA-012`) | Chưa xác minh Required Reviewers trên GitHub Web | **CHẶN P0** |
| PostgreSQL Migration Validation (Local PG 17.12) | `PASS` | `verify_schema_integrity.py` (`67` bảng, `91` FKs, `0` drift, `0` orphans) | **ĐẠT (Local)** |
| Security Findings (`WA-009`, `WA-010`) | `PASS` | `0` exposed secrets; 2 High `npm audit` đã đánh giá & deferred | **ĐẠT** |
| Database Recovery Evidence (`WA-020`) | `PASS` | `verify_isolated` RTO `69.62s`, `68/68` bảng, `474/474` dòng | **ĐẠT (Local)** |
| Release Workflow (`deploy.yml`) | `PASS` *(static)* | Có CI gate, `concurrency`, Trivy, immutable `@sha256:` digest | **ĐẠT (Mã nguồn)** |
| Regression Tests (`WA-021`) | `PASS` | `167/167` pytest (`30.10s`), `36/36` Next.js build, `4/4` Playwright E2E | **ĐẠT** |

---

## 2. Kiểm toán Thực tế Hạ tầng trong Repository (`P11.B0.2`)

| Thành phần | Đường dẫn thực tế | Trạng thái hiện tại | Lỗ hổng / Khoảng trống phát hiện (Gap) | Mức độ |
|---|---|---|---|---|
| **Docker Compose Prod** | `infra/docker-compose.prod.yml` | Mới chỉ có cấu hình | (1) Dùng `postgres:16-alpine` lệch Supabase PG 17.12; (2) Thiếu `celery_beat` cho lịch backup 23:55; (3) Thiếu `mem_limit`/`cpus` và `logging` rotation; (4) Thiếu healthcheck cho `frontend`, `celery_worker`, `qdrant`, `nginx`; (5) Dùng mutable `:${IMAGE_TAG:-latest}` thay vì digest. | **P1** |
| **Nginx Reverse Proxy** | `infra/nginx/careeros.conf` | Mới chỉ có cấu hình | (1) Chỉ listen cổng `80` (chưa có block `443 ssl http2` + redirect HTTP→HTTPS); (2) Chưa chặn public `/metrics`, `/docs`, `/openapi.json`; (3) Chưa có location riêng cho `/api/v1/billing/webhooks/payos` (no-redirect, rate-limit); (4) Thiếu `Content-Security-Policy` & `Permissions-Policy`. | **P0** |
| **Prometheus & Alerts** | `infra/prometheus/alerts.yml`, `prometheus.yml` | Mới chỉ có cấu hình | Thiếu alert **Disk >80%/90%**, **Backup age >26h**, **Container restarts**, và **payOS/SePay webhook failures** (hiện chỉ ghi Vietcombank mismatch). | **P1** |
| **Grafana Dashboards** | `infra/grafana/` | Mới chỉ có cấu hình | Chưa chạy thực tế trên VPS/Staging để xác minh thu thập metric & bắn alert. | **P1** |
| **DR Rehearsal & Backup Scripts** | `infra/scripts/{backup_db.sh,restore_db.sh,rehearse_dr_isolated.sh}` + `backend/app/modules/admin/backup_service.py` | **Đã kiểm chứng thực tế trên Local PG 17.12** (`backup_service.py` RTO `69.62s`); bash scripts chưa chạy trên Linux VPS | Cần diễn tập bash script `rehearse_dr_isolated.sh` trên Linux VPS thực tế có `pg_dump`/`pg_restore`. | **P0** |
| **Rollback Script** | `infra/scripts/rollback_release.sh` | Đã cứng hóa ở Wave A (chặn `--downgrade-db`) | Chưa kiểm thử thực tế trên Staging Docker host. | **P1** |
| **Linux VPS / Domain / DNS / TLS** | *Không tồn tại trong repo* | **Chưa cấp phát / Chưa có quyền truy cập** | Chưa xác minh VPS provider thực tế (không mặc định Hetzner), OS, firewall UFW, SSH key, DNS A/AAAA, Let's Encrypt TLS. | **P0 (`BLOCKED`)** |
