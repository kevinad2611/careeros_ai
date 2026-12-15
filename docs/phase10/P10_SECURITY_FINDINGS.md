# P10.1 — Báo cáo Kiểm toán Bảo mật (`P10_SECURITY_FINDINGS.md`)

- **Chế độ kiểm toán:** Read-Only Static & Architecture Security Review (không pentest xâm nhập, không in credentials/PII).

## 1. Bảng Phân loại Phát hiện Bảo mật

| ID | Mức độ | Hạng mục | Mô tả phát hiện & Bằng chứng | Đề xuất khắc phục | Phase xử lý |
|---|---|---|---|---|---|
| **SEC-01** | **High** | Admin Step-Up MFA | `backend/app/modules/admin/rbac.py` chưa có cơ chế kiểm tra MFA (`aal2`/TOTP) cho các hành động đặc quyền cao (`plans:publish`, `payments:refund`, `rbac.roles:assign`). | Bắt buộc kiểm tra claim `aal == "aal2"` (hoặc step-up token) trước khi thực thi các quyền cấp cao. | `P10.5` |
| **SEC-02** | **High** | Maker-Checker Đối soát Tài chính | `BillingService.approve_reconciliation` (`backend/app/modules/billing/service.py`) chưa chặn `item.submitted_by == actor.user.id`, cho phép cùng 1 tài khoản vừa nhập sao kê Bước 1 vừa tự phê duyệt kích hoạt gói Bước 2. | Bổ sung guard `if item.submitted_by == actor.user.id: raise 403 SELF_APPROVAL_FORBIDDEN` (tương tự `PlanCatalogService`). | `P10.3` / `P10.4` |
| **SEC-03** | **High** | Production Secrets & R2/VCB Chưa sẵn sàng | Môi trường hiện tại thiếu `VCB_*`, `R2_*`, `SENTRY_DSN`, `SUPABASE_SERVICE_ROLE_KEY`; local vẫn dùng `HS256` với `SUPABASE_JWT_SECRET` (chưa xác minh JWKS `ES256` trên Production). | Thiết lập secret store trên VPS Production, chạy `preflight_prod.py` bắt buộc `PASSED`, rà JWT `ES256` JWKS theo `P10.2`. | `P10.2` / `P10.3` |
| **SEC-04** | **Medium** | Rate Limiting cho `/admin/*` & `/billing/orders` | Redis rate limiter hiện mới áp dụng cho `/auth/*` và AI endpoints; chưa có giới hạn tần suất tạo đơn `/billing/orders` (chống spam đơn rác/cạn bảng `reconciliation_items`) và `/admin/*`. | Gắn rate limit (VD: 10 đơn/giờ/user cho `/billing/orders`, 120 req/phút cho `/admin/*`). | `P10.4` / `P10.5` |
| **SEC-05** | **Medium** | Legacy Endpoint `/api/v1/subscription/dev/complete-payment` | Endpoint dev sandbox còn tồn tại trong `subscription/router.py` (dù có guard `app_env == "development"`). | Đảm bảo test negative khẳng định trả `403/404` khi `APP_ENV=production` và cân nhắc chỉ mount route khi `app_env == "development"`. | `P10.5` |
| **SEC-06** | **Low** | Chưa có RLS (Row-Level Security) trên PostgreSQL | Bảo vệ dữ liệu đa người dùng hiện thực thi 100% ở tầng Backend (`user_id == current_user.id`); chưa kích hoạt Postgres RLS phòng thủ chiều sâu (defense-in-depth). | Đánh giá bật RLS hoặc bổ sung test IDOR tự động bao phủ toàn bộ 92 paths ở `P10.5`. | `P10.5` |

## 2. Các Kiểm soát Bảo mật Đã Xác minh Đạt (`Compliant`)
- **RBAC Deny-by-Default:** Mọi endpoint `/api/v1/admin/*` đều qua `require_permission(...)`, ghi `rbac.access_denied` vào `admin_audit_events`.
- **Chống tự nâng quyền:** Chặn operator tự cấp `super_admin` (`test_cp_t02` pass).
- **Plan 4-Eyes Approval:** `PlanCatalogService.approve_plan_version` chặn người tạo tự duyệt (`403 SELF_APPROVAL_FORBIDDEN`).
- **Audit Redaction:** `redact_sensitive_fields` che `password`, `secret`, `token`, `api_key`, `account_number`, `cvv`, `private_key` trước khi lưu DB.
- **Security Headers & CORS:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, CORS whitelist cấu hình qua env.
- **Consent Nội dung Nhạy cảm:** `BilingualContentService` chặn gửi dữ liệu `is_sensitive=true` ra AI khi `bilingual_auto_translate_consent=false`.
