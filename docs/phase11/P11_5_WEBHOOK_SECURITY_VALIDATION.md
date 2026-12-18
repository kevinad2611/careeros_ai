# P11.5.4 — XÁC MINH BẢO MẬT WEBHOOK HMAC-SHA256

**Baseline SHA:** `c933e34` · **Môi trường:** Pytest Isolated (`backend/tests/unit/`)  
**Trạng thái:** **`PASS`** (`WC-007` → `WC-011`)

---

## Kết quả Kiểm thử Xác thực Chữ ký payOS (`pytest -q`, Exit code `0`)

| Test ID | Kịch bản kiểm thử | Hàm test thực thi | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|
| **WC-007** | Chữ ký HMAC-SHA256 hợp lệ | `test_payos_request_and_webhook_hmac_sha256_verification` + `test_payos_webhook_activates_subscription_and_is_idempotent` | Chữ ký 64 hex khớp, kích hoạt đúng 1 lần (`status='paid'`) | `PASS` |
| **WC-008** | Chữ ký sai / rỗng | `test_payos_webhook_rejects_invalid_signature_with_401` + `test_wc008_wc009_...` | Trả `401 PAYOS_INVALID_SIGNATURE`, ghi nhận vào `PaymentWebhookInbox`, `0` kích hoạt | `PASS` |
| **WC-009** | Payload bị sửa đổi sau khi ký (`amount: 99000 -> 1`) | `test_wc008_wc009_missing_and_modified_payload_rejected_401` | Từ chối `401 PAYOS_INVALID_SIGNATURE` qua `hmac.compare_digest` | `PASS` |
| **WC-010** | Thanh toán thiếu tiền / sai số tiền | `test_payos_webhook_blocks_amount_mismatch_without_activating` | Chuyển nhánh mismatch, **tuyệt đối không kích hoạt** `Subscription` | `PASS` |
| **WC-011** | `orderCode` không tồn tại | `test_wc011_unknown_order_never_activates_subscription` | Không tạo `Payment` hay `Subscription`, xử lý an toàn không crash `500` | `PASS` |

- **An toàn Log:** `PAYOS_CHECKSUM_KEY` không bao giờ được ghi vào log, response, hay `PaymentWebhookInbox`.
