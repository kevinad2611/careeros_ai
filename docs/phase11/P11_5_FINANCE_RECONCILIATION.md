# P11.5.7b — BÁO CÁO ĐỐI SOÁT TÀI CHÍNH (FINANCE RECONCILIATION)

**Baseline SHA:** `c933e34` · **Môi trường:** Local Verified (Code/CSV) + Production Pending  
**Trạng thái:** `PASS` *(Cơ chế đối soát & Maker-Checker trong mã nguồn)* · **`BLOCKED`** *(Chưa có giao dịch tiền thật `WC-018` để Finance đối chiếu sao kê)*

---

## Kiểm chứng Cơ chế Đối soát Hiện hữu
- **Đối soát tự động payOS / SePay:** Đối chiếu `orderCode`, `amount_vnd`, chữ ký `HMAC-SHA256` / `Apikey`, ghi nhận `PaymentWebhookInbox` và `payments`.
- **Đối soát thủ công & Maker-Checker (`/admin/reconciliations`):** Nhập sao kê CSV/XLSX, kiểm tra trùng giao dịch, **chặn tự phê duyệt (`403 SELF_APPROVAL_FORBIDDEN`)**, xuất báo cáo doanh thu `GET /api/v1/admin/revenue/export` tách bạch Cash Collected, Recognized Revenue, MRR và Refunds.
- **Điều kiện đóng `WC-018`:** Finance đối chiếu sao kê ngân hàng/payOS của giao dịch thật `WC-017` với bảng `payments` và ký nghiệm thu.
