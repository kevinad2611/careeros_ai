# P11.5.5 — BÁO CÁO KIỂM THỬ PAYMENT IDEMPOTENCY (10x TUẦN TỰ & 20x ĐỒNG THỜI)

**Baseline SHA:** `c933e34` · **Môi trường:** Pytest Async Isolated (`backend/tests/unit/test_phase11_wave_c_payment_acceptance.py`)  
**Trạng thái:** **`PASS`** (`WC-012`, `WC-013`)

---

## 1. Cơ chế Chống Trùng lặp Đã Xác minh
- Deduplication theo `event_id` duy nhất trên bảng `payment_webhook_inbox` (`payos:<reference>`).
- Khóa dòng `SELECT ... FOR UPDATE` trên `orders` trong transaction nguyên tử.
- Kiểm tra trạng thái đơn (`order.status == 'paid'`) trước khi ghi nhận thanh toán và kích hoạt thuê bao.

## 2. Kết quả Thực thi Kiểm thử (`pytest -q`, Exit code `0`)
- **`WC-012` — 10 lần gửi trùng tuần tự (`test_wc012_ten_sequential_duplicate_webhooks_activate_exactly_once`):**
  - Kết quả thực tế: **`1` lần `paid`**, **`9` lần `already_processed`**, tối đa `1` `Subscription`, `order.status == 'paid'`.
- **`WC-013` — 20 callbacks đồng thời (`test_wc013_twenty_concurrent_webhooks_prevent_double_activation`):**
  - Dùng `asyncio.gather` mô phỏng 20 request song song qua khóa dòng DB: **`1` lần `paid`**, **`19` lần `already_processed`**, **0 double activation**, **0 race condition**.
