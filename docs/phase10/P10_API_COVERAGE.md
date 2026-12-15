# P10.1 — Ma trận Độ phủ API (`P10_API_COVERAGE.md`)

- **Nguồn xác minh:** Trích xuất trực tiếp từ `app.main.app.openapi()` trên SHA `6eec20a`.
- **Tổng quy mô:** **92 đường dẫn OpenAPI** · **104 HTTP operations** trên **17 nhóm tag** (toàn bộ tuân thủ prefix `/api/v1`, giữ tương thích ngược 100%).

## 1. Ma trận Độ phủ theo Phân hệ Trọng yếu

| Phân hệ | Nhóm Endpoint (`/api/v1/...`) | Số ops | Trạng thái | Kiểm soát Auth / RBAC / Idempotency |
|---|---|---:|---|---|
| **System** | `GET /health` | 1 | Implemented | Public, trả envelope chuẩn + `request_id` |
| **Auth** | `/auth/{register,login,refresh,logout,verify-email,forgot-password,reset-password}` | 7 | Implemented | JWT + HttpOnly refresh cookie + Redis rate limit |
| **User Profile & Taxonomy** | `GET /users/career-taxonomy`, `GET/PUT /users/profile`, `POST/DELETE /users/profile/avatar` | 5 | Implemented | JWT + chống IDOR; `/career-taxonomy` đọc DB + fallback |
| **Resume & JD Match** | `/resume` (upload, list, detail, analyze, generate-from-profile, match-jd, jd-matches, sync, cover-letter) | 11 | Implemented | JWT + AI Quota Guard + ownership check |
| **Career Coach** | `/career/{roadmap,skill-gap,milestones,draft-deliverable}` | 5 | Implemented | JWT + AI Quota Guard + validator ≥12 hành động |
| **Portfolio** | `/portfolio` (list, generate, public/{slug}, custom-domain) | 4 | Implemented | JWT (trừ `/public/{slug}`), gating gói Premium |
| **Growth v2.1 Modules** | `/interview/*` (5), `/salary/*` (3), `/learning/*` (3), `/linkedin/*` (4), `/analytics/*` (5), `/referral/*` (2) | 22 | Implemented | JWT + tier gating + AI Gateway |
| **Legacy Subscription** | `/subscription/{status,checkout,webhook/vnpay,webhook/momo,dev/complete-payment}` | 5 | Implemented (Legacy) | HMAC verify cho webhook; `/dev/complete-payment` cần rà kỹ guard `app_env == development` |
| **Enterprise RBAC & Admin** | `/admin/{me/permissions,dashboard/summary,roles,role-assignments,users,feature-flags,configs,audit-logs}` | 15 | Implemented | Deny-by-default `require_permission(...)` + audit redaction. **Thiếu:** Step-up MFA (`aal2`) cho hành động nhạy cảm |
| **Plan Catalog & Entitlements** | `GET /catalog/plans`, `/admin/plans` (GET, POST, PATCH, submit, approve, publish, archive) | 8 | Implemented | 4-eyes approval (`403 SELF_APPROVAL_FORBIDDEN`), immutable published (`409`). **Partial:** `quota_ledger.py` đã có unit test nhưng chưa gắn làm dependency chính thay thế hoàn toàn `subscription/quota.py` |
| **Vietcombank Billing & Reconciliation** | `/billing/{gateways,orders,orders/{id}}`, `/admin/payment-reconciliations` (list, verify, approve, reject), `/admin/orders/{id}/refund` | 9 | **Partially Implemented** | Idempotent `create_order` & `approve`; chặn cổng tắt `403`. **Thiếu:** 4-eyes maker≠checker ở `approve_reconciliation`; chưa có webhook/statement import tự động từ ngân hàng |
| **Bilingual Content Engine** | `/i18n/{preferences,content/source,content/.../en,jobs/{id}}` | 6 | **Partially Implemented** | Đủ API & `TranslationValidator`. **Thiếu:** Chưa tự động kích hoạt từ `ProfileService`/`PortfolioService` khi người dùng bấm Lưu; chưa có endpoint `POST /i18n/jobs/{id}/retry` |
| **Master Data Taxonomy** | `/admin/taxonomy` (GET, POST/PATCH/DELETE nodes, POST/DELETE aliases) | 6 | Implemented | `master_data:read` / `master_data:write`, chặn xóa `409 TAXONOMY_IN_USE`, audit đầy đủ |
| **AI FinOps & Revenue Export** | `/admin/ai-ops/*`, `/admin/revenue/*` | 0 | **Missing** | Đề xuất triển khai ở `P10.7` và `P10.8` |

## 2. Đánh giá Nhanh Hợp đồng API
- **Envelope chuẩn:** Toàn bộ endpoint kiểm tra đều trả `{ "data": ..., "meta": { "request_id": ... } }` hoặc `{ "error": ... }`.
- **Rate Limiting:** Đã có cho `auth` và `AI endpoints`, nhưng chưa áp dụng rate limit riêng cho `/admin/*` và `/billing/orders` (xem `P10_SECURITY_FINDINGS.md`).
