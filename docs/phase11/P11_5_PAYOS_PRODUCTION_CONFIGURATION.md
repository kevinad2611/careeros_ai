# P11.5.2–P11.5.3 — CẤU HÌNH PAYOS & ĐĂNG KÝ HTTPS WEBHOOK PRODUCTION

**Baseline SHA:** `c933e34` · **Môi trường:** Local Verified + Production Spec  
**Trạng thái:** `PASS` *(Local `WC-003` & Live API Create/Cancel `Gateway #37246`)* · **`BLOCKED`** *(Production HTTPS Webhook Registration `WC-005`, `WC-006`)*

---

## 1. Xác minh Cấu hình payOS (`WC-003`, `WC-004`)
- **Biến môi trường thực tế trong `backend/app/core/config.py`:** `PAYOS_CLIENT_ID`, `PAYOS_API_KEY`, `PAYOS_CHECKSUM_KEY`, `PAYOS_GATEWAY_ID` (`37246`), `PAYOS_API_BASE_URL` (`https://api-merchant.payos.vn`).
- **Kiểm chứng API `GET /api/v1/billing/gateways` (2026-12-18):**
  - Kết quả: `GW: payos | enabled=True | primary=True | ready=True | rank=1` (Exit code `0`, `0` secrets trả về).
- **Kiểm chứng Live API `Gateway #37246` (đã chạy 2026-12-17):** Tạo link thanh toán & VietQR thật thành công (`PAYMENT_LINK_ID: 27c785b259ec46e69aafe13067d8d5ae`, `BANK_BIN: 970422`, TK `*********2072`) và hủy sạch (`HTTP 200`, `CODE: 00`).

## 2. Hướng dẫn Đăng ký HTTPS Webhook Production (`P11.5.3` — `BLOCKED`)
Chỉ thực hiện sau khi **Wave A = GO**, **Wave B = GO**, có tên miền HTTPS thật và phê duyệt Change Request:
1. Endpoint Backend: `https://<PRODUCTION_DOMAIN>/api/v1/billing/webhooks/payos` (`POST`, không redirect, không yêu cầu JWT người dùng, bypass Cloudflare Bot Challenge).
2. Đăng nhập `https://my.payos.vn` → Kênh thanh toán **`#37246`** → cấu hình Webhook URL → bấm **Xác nhận** (payOS gửi test ping và nhận `200 OK`).
3. Lưu ảnh chụp xác nhận đăng ký Webhook thành công (che khóa bí mật) để đóng `WC-005` & `WC-006`.
