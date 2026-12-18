# P11.5.6 — BÁO CÁO TOÀN VẸN SUBSCRIPTION, QUOTA & PAYMENT LEDGER

**Baseline SHA:** `c933e34` · **Môi trường:** Pytest Suite (`171/171 PASS`)  
**Trạng thái:** **`PASS`** (`WC-014`, `WC-015`, `WC-016`)

---

## Bằng chứng Kiểm thử Liên kết Nghiệp vụ
- **Payment → Subscription → Plan Version (`WC-014`):** `test_payos_payment_gateway.py`, `test_vietcombank_billing.py`, và `test_phase11_wave_c_payment_acceptance.py` xác nhận đơn hàng trả đúng `amount_vnd` khớp `PlanVersion.price_vnd` mới kích hoạt đúng gói (`Free 0 / Basic 49k / Pro 99k / Premium 299k`), không cấp sai gói, không cấp khi thiếu tiền hoặc sai chữ ký.
- **Quota Ledger (`WC-015`):** `quota_reservations` + `require_ai_quota` hợp nhất 1 nguồn duy nhất, chống trừ trùng khi retry (kiểm chứng qua các test quota trong `171/171` pytest).
- **Payment Ledger & Audit Trail (`WC-016`):** Mọi thay đổi trạng thái thanh toán, bật/tắt cổng thanh toán và phê duyệt Maker-Checker đều ghi nhận append-only vào `admin_audit_events`.
