# P11.4.4 — BÁO CÁO DIỄN TẬP KHÔI PHỤC DR B3 (ISOLATED RESTORE REPORT)

**Task ID:** `P11.4.4` (`WB-020` → `WB-025`)  
**Ngày diễn tập gần nhất:** 2026-12-17 (xác minh lại schema integrity ngày 2026-12-18)  
**Môi trường diễn tập:** PostgreSQL 17.12 — Schema cô lập tạm `restore_verify_6f3bc96e22` *(tuyệt đối không ghi đè schema `public`)*  
**Trạng thái:** `PASS` *(Trên PostgreSQL 17.12 cục bộ qua `DatabaseBackupService`)* · **`BLOCKED`** *(Diễn tập bash script `infra/scripts/rehearse_dr_isolated.sh` bằng `pg_dump`/`pg_restore` + khởi động Docker container ứng dụng trên Linux VPS thực tế)*

---

## 1. Kết quả Diễn tập Thực tế Đã Kiểm chứng (`DatabaseBackupService` trên PG 17.12)

| Bước diễn tập | Kết quả thực tế | Thời lượng | Trạng thái |
|---|---|---:|---|
| **1. Tạo Master Backup (`AES-256-GCM`)** | `master_2026-12-17_070452.snapshot.json.gz.enc` + `.manifest.json` (`68` bảng, `474` dòng, `alembic=021_career_governance_reviews`) | ~12s | `PASS` |
| **2. Tạo Daily Delta Backup** | `daily_2026-12-17_070504.delta.json.gz.enc` gắn `parent_backup_id = master_2026-12-17_070452` | ~2s | `PASS` |
| **3. Kiểm tra 2-Month Retention Prune** | Xóa sạch thư mục quá hạn `2025-01`, giữ nguyên `["2026-12", "2026-11"]` | <1s | `PASS` |
| **4. Step 1 — Verify SHA-256 & AES-256-GCM** | Giải mã & xác thực toàn vẹn 1 Master + 1 Daily Delta trước khi chạm DB | `23 ms` | `PASS` |
| **5. Step 2 — Restore Master vào Schema cô lập** | Khôi phục toàn bộ `474` dòng vào `restore_verify_6f3bc96e22` | `36,013 ms` | `PASS` |
| **6. Step 3 — Replay Daily Delta tuần tự** | Áp dụng `daily_2026-12-17_070504` (`INSERT ... ON CONFLICT DO UPDATE`) | `0 ms` | `PASS` |
| **7. Step 4 — Post-Restore Reconciliation & Cleanup** | Khớp **68/68 bảng, 474/474 bản ghi**, sau đó `DROP SCHEMA "restore_verify_6f3bc96e22" CASCADE` sạch sẽ | `16,134 ms` | `PASS` |
| **Tổng RTO thực đo (DB Layer)** | **`69.62 giây` (`1.16 phút`)** — vượt xa mục tiêu **RTO ≤ 4 giờ** | **`69.62 s`** | `PASS` |

## 2. Yêu cầu Hoàn thiện B3 trên Linux VPS Staging (Để mở khóa Production)
1. Chạy `infra/scripts/rehearse_dr_isolated.sh` trên Linux VPS có `pg_dump` / `pg_restore` vào database trống `careeros_dr_test`.
2. Trỏ container `backend` thử nghiệm vào `careeros_dr_test`, chạy smoke tests (`/api/v1/health`, `/api/v1/billing/gateways`, `/api/v1/career-domain/occupations`), đo **End-to-End RTO** (bao gồm thời gian khởi động container) và lưu log làm bằng chứng SRE ký duyệt.
