# P11.4 — QUY TRÌNH ROLLBACK ỨNG DỤNG (APPLICATION ROLLBACK RUNBOOK)

**Task ID:** `P11.4` / Section 7 (`WB-026`)  
**Script chuẩn:** `infra/scripts/rollback_release.sh`  
**Trạng thái:** `IMPLEMENTED` *(Script đã cứng hóa ở Wave A + kiểm chứng unit test `test_p11_2_6_rollback_script_blocks_automatic_db_downgrade`)* · **`BLOCKED`** *(Chưa diễn tập thực tế trên Staging Docker Host)*

---

## 1. Nguyên tắc Bất biến
- **Application Rollback** và **Database Recovery** là **2 quy trình tách biệt hoàn toàn**.
- **Cấm tuyệt đối** tự động chạy `alembic downgrade` khi rollback container ứng dụng (`rollback_release.sh` trả `exit 1 [BLOCKED]` nếu truyền `--downgrade-db`).

## 2. Quy trình Thực thi Rollback Ứng dụng (Staging / Production)
1. Xác định digest ổn định trước đó trên VPS:
   ```bash
   cat /opt/careeros/.current_image_tag
   cat /opt/careeros/.current_backend_digest
   cat /opt/careeros/.current_frontend_digest
   ```
2. Xác nhận schema hiện tại tương thích ngược (toàn bộ migration `019..021` là additive-only nên phiên bản ứng dụng trước vẫn đọc/ghi an toàn).
3. Thực thi rollback chỉ ứng dụng:
   ```bash
   cd /opt/careeros
   bash infra/scripts/rollback_release.sh <PREVIOUS_APPROVED_IMAGE_TAG>
   ```
4. Xác minh tự động: script chờ 5 giây, gọi `curl -fsS http://127.0.0.1/api/v1/health`, cập nhật `.current_image_tag`, và kỹ sư kiểm tra nhanh `/api/v1/billing/gateways` + nhật ký lỗi Sentry/Grafana.
5. Nếu lỗi do hỏng dữ liệu DB (không phải lỗi code ứng dụng): **không dùng script này** — chuyển sang quy trình **Database Recovery (`restore_db.sh` / `DatabaseBackupService`)** có phê duyệt `Super Admin`.
