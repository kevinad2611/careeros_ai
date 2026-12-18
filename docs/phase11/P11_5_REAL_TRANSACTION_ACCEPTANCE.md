# P11.5.7 — NGHIỆM THU GIAO DỊCH TIỀN THẬT (REAL TRANSACTION ACCEPTANCE)

**Baseline SHA:** `c933e34` · **Môi trường:** Production (Chưa thực thi)  
**Trạng thái:** **`BLOCKED`** (`WC-017` — Tuyệt đối không thay thế bằng giao dịch mô phỏng)

---

## Điều kiện Chặn (Preconditions chưa thỏa)
1. Wave A = `BLOCKED`, Wave B = `BLOCKED`.
2. Production HTTPS Webhook (`/api/v1/billing/webhooks/payos`) chưa được đăng ký trên `my.payos.vn`.
3. Chưa có văn bản phê duyệt giao dịch tiền thật từ **Finance**, **Product Owner** và **SRE**.

## Biểu mẫu Bằng chứng Chờ Điền khi Thực thi Giao dịch Thật (`2.000–49.000 VNĐ`)
- Internal Order ID: `PENDING`
- payOS Payment Link ID: `PENDING`
- Transaction Reference: `PENDING`
- Amount / Currency: `PENDING` (VNĐ)
- Webhook Timestamp & Signature Verification: `PENDING`
- Subscription Activation Timestamp & Quota Check: `PENDING`
- Masked Bank Account & Finance Sign-Off: `PENDING`
