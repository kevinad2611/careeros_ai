# P11.5.1 — KIỂM TOÁN KIẾN TRÚC THANH TOÁN (PAYMENT ARCHITECTURE AUDIT)

**Baseline SHA:** `c933e34` · **Môi trường:** Repository Audit + Local Runtime  
**Trạng thái:** **`PASS`** (Kiến trúc & ranh giới giao dịch nhất quán, 0 lỗi thiết kế P0)

---

## 1. Bản đồ Kiến trúc Thanh toán Thực tế (Payment Architecture Map)

| Bước nghiệp vụ | Module / File thực tế | Bảng Database liên quan |
|---|---|---|
| 1. Chọn gói & Xem cổng đang bật | `frontend/src/features/subscription/components/VietcombankCheckoutCard.tsx` → `GET /api/v1/billing/gateways` | `plan_versions`, `feature_flags`, `config_versions` |
| 2. Tạo đơn hàng & Link VietQR | `backend/app/modules/billing/router.py` → `BillingService.create_order` → `PayOSGatewayAdapter.create_payment_link_async` | `orders`, `payment_attempts` |
| 3. Nhận Webhook từ payOS / SePay | `POST /api/v1/billing/webhooks/payos` · `POST /api/v1/billing/webhooks/sepay` | `payment_webhook_inbox` |
| 4. Xác thực chữ ký & Chống trùng | `PayOSGatewayAdapter.verify_webhook` (`hmac.compare_digest`) + lookup `PaymentWebhookInbox` | `payment_webhook_inbox` (unique `event_id`) |
| 5. Đối chiếu số tiền & Kích hoạt | `BillingService.handle_payos_webhook` (`SELECT ... FOR UPDATE` trên `Order`) → cập nhật `Order.status='paid'`, ghi `Payment`, kích hoạt `Subscription`, cập nhật `Quota` | `orders`, `payments`, `subscriptions`, `quota_reservations`, `admin_audit_events` |
| 6. Quản trị cổng & Đối soát | `/admin/payment-gateways` (`GET/PATCH /api/v1/admin/payment-gateways`), `/admin/reconciliations` (Maker-Checker 2 người) | `feature_flags`, `config_versions`, `reconciliation_items`, `admin_audit_events` |

## 2. State Machine & Ranh giới Transaction
- **Order States:** `pending` → `paid` | `failed` | `expired` | `refunded` | `disputed`.
- **Database Transaction Boundary:** Toàn bộ bước (4) → (5) chạy trong **1 transaction nguyên tử**; sai chữ ký trả `401`, thiếu tiền/lệch tiền không kích hoạt `Subscription` và ghi nhận cảnh báo đối soát.
- **Bảo toàn 4 gói thương mại:** `0 / 49.000 / 99.000 / 299.000 VNĐ` giữ nguyên 100%; thứ tự cổng `payOS (P0) → SePay (P1) → Vietcombank (P2)`; 4 cổng phụ (`VNPay`, `MoMo`, `ZaloPay`, `Viettel Money`) tắt mặc định.
