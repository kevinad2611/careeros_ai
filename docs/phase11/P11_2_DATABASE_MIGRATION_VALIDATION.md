# P11.2 — BÁO CÁO MIGRATION & TÍNH TOÀN VẸN CƠ SỞ DỮ LIỆU (WAVE A)

**Task ID:** `P11.2` (`P11.2.1` → `P11.2.6`)  
**Nhánh triển khai:** `phase11/wave-a-ci-db-hardening`  
**Ngày thực hiện:** 2026-12-18  
**Trạng thái tổng thể:** `PASS` (Schema Integrity, Linear Chain, Local PostgreSQL 17.12, Isolated DR Restore) · `BLOCKED` (chỉ riêng lượt chạy thực tế của service container `postgres:17-alpine` trên GitHub Actions runner cho đến khi mở PR)

---

## 1. Kiểm toán Kiến trúc Database (`P11.2.1`)

- **Database Engine:** `PostgreSQL 17.12 on aarch64-unknown-linux-gnu`
- **ORM / Migration:** `SQLAlchemy 2.1.10`, `Alembic 1.20.1`, metadata đăng ký tập trung tại `backend/alembic/env.py`.
- **Chuỗi Migration đã xác minh (`test_wa015_alembic_single_head_and_linear_018_to_021_chain`):**
  `001..017` → `018_taxonomy_master_data` → `019_career_occupations_core` → `020_career_paths_competencies` → **`021_career_governance_reviews (head)`** *(đơn nhánh, không có fork, không có `022_organization_foundation`)*.
- **Extensions hiện hữu:** `pg_stat_statements`, `pgcrypto`, `plpgsql`, `supabase_vault`, `uuid-ossp`.

---

## 2. Kiểm thử PostgreSQL 17 trong CI (`P11.2.2`)

Đã tích hợp job `db-migration-ci` vào `.github/workflows/ci.yml` dùng service container **`postgres:17-alpine`** cách ly hoàn toàn (tài khoản tạm `careeros_ci` / `careeros_ci_ephemeral_only`, tuyệt đối không dùng Production credentials) chạy đúng 6 bước tuần tự:
1. `alembic heads` & `alembic history -r -5:head`
2. `alembic upgrade head` (nâng cấp từ DB trắng)
3. Xác minh `alembic current == alembic heads == 021_career_governance_reviews`
4. `alembic check` (0 pending autogenerate operations)
5. Chạy lặp `alembic upgrade head` (kiểm chứng tính idempotent — `WA-018`)
6. `python scripts/verify_schema_integrity.py` (`WA-017`)

---

## 3. Xác minh Tính Toàn vẹn Schema (`P11.2.3`)

Đã xây dựng và chạy thực tế `backend/scripts/verify_schema_integrity.py` (chế độ read-only) đối với PostgreSQL 17.12:
- **Exit code:** `0` (`[PASS] All PostgreSQL schema integrity & constraint checks passed.`)
- **Thông số thực tế:**
  - `alembic_version`: `021_career_governance_reviews`
  - Bảng nghiệp vụ (`public`): **67 bảng** (`68` bảng tính cả `alembic_version`)
  - **91** Foreign Keys · **38** Unique Constraints · **630** Check Constraints · **180** Indexes · **0** Triggers · **0** RLS Policies
  - **0 bản ghi mồ côi (orphaned FK)** trên `user_profiles`, `orders`, `career_user_positions`.

---

## 4. Kiểm thử Nâng cấp, Lỗi Migration & Recovery (`P11.2.4` & `P11.2.5`)

- **Kiểm thử lỗi giao dịch (`WA-019`):** `test_wa019_transactional_constraint_failure_rolls_back_cleanly` chứng minh khi xảy ra `IntegrityError` (vi phạm `CHECK`) giữa giao dịch migration, PostgreSQL/SQLAlchemy tự động rollback toàn bộ thay đổi dở dang và bảo toàn nguyên trạng dữ liệu trước lỗi.
- **Diễn tập khôi phục trên DB cô lập (`WA-020`):** Đã thực thi diễn tập thực tế bằng `DatabaseBackupService` (AES-256-GCM + SHA-256) vào schema cô lập `restore_verify_*` trên PostgreSQL 17.12:
  - Bước 1 Master (`master_2026-12-17_070452`) → Bước 2 Daily Delta (`daily_2026-12-17_070504`) → Đối soát **68/68 bảng, 474/474 bản ghi**, **RTO = `69.62s`**, tự động xóa schema cô lập sạch sẽ.

---

## 5. Chiến lược Backup & 3 Phương án Rollback Độc lập (`P11.2.6`)

> **Quy tắc bắt buộc:** Downgrade `021 → 018` có thao tác `DROP TABLE` **KHÔNG được coi là rollback bảo toàn dữ liệu** và **bị cấm chạy tự động** khi rollback ứng dụng.

### A. Application Rollback (Không đụng DB)
- Sử dụng `infra/scripts/rollback_release.sh <previous_image_tag_or_digest>`.
- Script đã được khóa cứng từ chối cờ `--downgrade-db` (`exit 1 [BLOCKED]`), chỉ kéo lại image digest ổn định trước đó (`.current_backend_digest` / `.current_frontend_digest`) và kiểm tra `/api/v1/health`.

### B. Database Recovery (Phục hồi dữ liệu có phê duyệt)
- Hệ thống tự động chụp **Pre-Migration Backup** trước mỗi lần `alembic upgrade head` trong `deploy.yml` và chạy **Master ngày 01 + Daily Delta 23:55 hằng ngày** (AES-256-GCM + SHA-256, lưu 2 tháng liên tiếp trên Local Vault + Cloudflare R2 WORM).
- Khôi phục theo 2 bước: Step 1 Master → Step 2 Replay từng Daily Delta vào môi trường cô lập `verify_isolated` để kiểm chứng toàn vẹn trước khi thực thi phục hồi chính thức có phê duyệt `Super Admin`.

### C. Migration Recovery (Khắc phục theo từng Revision)
- Mọi migration `019`, `020`, `021` đều là **additive-only** và chạy trong **transactional DDL** của PostgreSQL (`Will assume transactional DDL`) → nếu lỗi giữa chừng, PostgreSQL tự rollback toàn bộ DDL mà không để lại trạng thái nửa vời. Nếu cần vá sau khi đã chạy thành công, luôn tạo **forward-only fix migration** thay vì downgrade phá hủy dữ liệu.
