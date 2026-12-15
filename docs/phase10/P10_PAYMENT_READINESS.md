# P10.1 — Ma trận Sẵn sàng Thanh toán (`P10_PAYMENT_READINESS.md`)

- **Phạm vi kiểm toán:** `backend/app/modules/billing/`, `backend/app/modules/subscription/`, `frontend/src/features/subscription/components/VietcombankCheckoutCard.tsx`, `AdminReconciliationsView.tsx`.
- **Bảo mật:** Không ghi số tài khoản, mật khẩu, khóa bí mật; không thực hiện giao dịch thật.

## 1. Kiểm toán Luồng Vietcombank Bank Transfer (P0)

| Thành phần | Trạng thái | Bằng chứng & Nhận xét |
|---|---|---|
| Order Creation (`POST /api/v1/billing/orders`) | **Implemented** | Lấy giá bất biến từ `plan_versions (published)`, chống client sửa tiền, hỗ trợ `idempotency_key`. |
| Unique Payment Reference | **Implemented** | Sinh mã duy nhất `COS<8HEX>` (cột `orders.payment_reference UNIQUE`). |
| Bank Transfer Instructions (`VCB_*`) | **Implemented (Chưa cấu hình secret)** | Đọc từ `config.py` (`VCB_*`), không hardcode. Hiện `backend/.env` local **chưa có** `VCB_*` nên `bank_config_ready = false`. |
| VietQR Generation | **Implemented (Chờ secret)** | Sinh URL chuẩn `img.vietqr.io` khi đủ `VCB_BANK_BIN` + `VCB_ACCOUNT_NUMBER` + `VCB_ACCOUNT_NAME`. VietQR chỉ là hướng dẫn thanh toán, không phải webhook xác nhận. |
| Reconciliation Source | **Partial** | Hiện chỉ hỗ trợ nhập tay từ sao kê qua UI `/admin/reconciliations`; chưa có bộ import file sao kê CSV/XLSX hoặc feed ngân hàng/đối tác. |
| Manual Verification Workflow (`verify` → `approve`) | **Implemented** | Sai tiền / sai mã tham chiếu / sai thụ hưởng → `mismatch`, chặn kích hoạt (`409`). |
| Maker-Checker Approval (2 người khác nhau) | **Defect / Missing (`High`)** | `verify_reconciliation` lưu `submitted_by`, `approve_reconciliation` lưu `resolved_by` **nhưng chưa chặn `submitted_by == resolved_by`** (cùng 1 nhân sự tài chính vẫn bấm được cả Bước 1 & Bước 2). Cần gia cố ở `P10.3`/`P10.4`. |
| Idempotency & Entitlement Activation | **Implemented** | `SELECT ... FOR UPDATE` trên `orders` & `subscriptions`; duyệt lặp trên đơn đã `paid` không cộng dồn hạn gói (đã test `CR-CP-002 (b)`). |
| Payment Ledger & Refund | **Implemented** | Ghi đồng bộ bảng `payments` lịch sử để KPI doanh thu khớp; `POST /admin/orders/{id}/refund` chuyển `refunded`, hạ gói về `free`, ghi audit. Chưa hỗ trợ hoàn tiền một phần (partial refund). |

## 2. Ma trận Trạng thái 5 Cổng Thanh toán

| Cổng | Adapter Exists | Flag Mặc định | Sandbox Tested | Production Configured | Production Approved | Production Active |
|---|---|---|---|---|---|---|
| **Vietcombank (P0)** | **Yes** (`VietcombankTransferAdapter`) | `true` | Unit test + Local UI *(chưa test tiền thật)* | **No** (`VCB_*` chưa cấu hình) | **No** *(chờ P10.3)* | **No** |
| **VNPay** | **Yes** (`VNPayAdapter` + legacy webhook) | `false` | Unit test HMAC | **No** | **No** | **No** |
| **MoMo** | **Yes** (`MoMoAdapter` + legacy webhook) | `false` | Unit test HMAC | **No** | **No** | **No** |
| **ZaloPay** | **Yes** (Skeleton `_DeferredGatewayAdapter`) | `false` | **No** | **No** | **No** | **No** |
| **Viettel Money** | **Yes** (Skeleton `_DeferredGatewayAdapter`) | `false` | **No** | **No** | **No** | **No** |

## 3. Kết luận Sẵn sàng Thanh toán
- **Trạng thái:** **NO-GO cho Production thanh toán thật** cho đến khi hoàn tất `P10.3` & `P10.4` (điền secret `VCB_*` từ secret store, thêm chặn maker ≠ checker trên `approve_reconciliation`, và chạy bằng chứng giao dịch giá trị nhỏ được PO/Finance duyệt).
