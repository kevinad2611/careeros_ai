# CareerOS AI v1.2 — Báo cáo Kiểm kê & Khoảng cách Hệ thống (GAP REPORT)

- **Giai đoạn:** Phase 0 — System Discovery (`CR-CP-001` + `CR-CP-002`)
- **Ngày kiểm kê:** 2026-12-14
- **Nguồn đối chiếu:** 8 tài liệu `*_CP_v1.2.md` so với mã nguồn live (`main` @ `4515fd8`) và Supabase PostgreSQL (`ap-southeast-1`).

---

## 1. Kiểm kê Hiện trạng Hệ thống (Live Baseline Inventory)

| # | Hạng mục kiểm kê | Trạng thái thực tế trong mã nguồn |
|---|---|---|
| 1 | **Frontend Routes & Components** | **20 routes** Next.js 15 App Router: `/`, `/login`, `/register`, `/verify-email`, `/forgot-password`, `/dashboard`, `/profile` (5-step wizard), `/resume` (4-step workflow + JD History & Sync), `/career`, `/portfolio`, `/p/[slug]`, `/interview`, `/salary`, `/learning`, `/analytics`, `/referral`, `/billing`, `/billing/result`, `/_not-found`. **Chưa có route `/admin`.** |
| 2 | **FastAPI Routers** | **12 routers** gắn dưới `/api/v1` trong `backend/app/main.py` (`auth`, `profile`, `resume`, `career`, `portfolio`, `subscription`, `interview`, `salary`, `linkedin`, `analytics`, `learning`, `referral`) + `/api/v1/health`, `/metrics`, `/api/v1/local-assets` (dev). **Chưa có router `/api/v1/admin` hay `/api/v1/billing`.** |
| 3 | **SQLAlchemy Models** | **32 bảng** đăng ký trên `Base.metadata` (16 MVP + 14 Growth v2.1 + 2 P8.13 JD Match). **Chưa có bảng RBAC, Control Panel, Feature Flags, Plan Catalog Versioning, Bank Transfer/Reconciliation, hoặc Bilingual Translation Engine.** |
| 4 | **Alembic Revision Head** | **`013_resume_jd_matches (head)`** (`001` → `013`). Schema DB đồng bộ 100% với ORM (`alembic check`: không có sai lệch). |
| 5 | **Supabase Auth Integration** | `backend/app/core/security.py` xác thực JWT **ES256 JWKS** (+ fallback HS256 dev/test), trả `AuthenticatedUser(user_id, email, role="authenticated")`. **Chưa có phân quyền đa vai trò (RBAC), scope, deny-by-default guard, hay MFA/step-up check cho Admin.** |
| 6 | **Payment Services** | `backend/app/modules/subscription/` hiện chỉ hỗ trợ `vnpay.py` và `momo.py` (cả 2 đang bật mặc định trên `/billing`) + `POST /subscription/dev/complete-payment` (chỉ dev). **Chưa có Vietcombank Bank Transfer (P0), chưa có Payment Adapter chuẩn, chưa có Payment Feature Flags (tắt mặc định các cổng khác), chưa có Order/PaymentAttempt/WebhookInbox/Reconciliation.** |
| 7 | **AI Gateway** | `backend/app/modules/ai_gateway/` có `PromptBuilder` (6 phần), `ModelRouter` (hardcoded theo feature), 4 providers (`gpt5`, `claude`, `gemini`, `ollama`), `OutputValidator`, `AIUsageLog` (`billable=bool`). **Chưa có Dynamic Config/Model Routing từ DB, chưa có AI Budget Guard / Admin AI Ops console.** |
| 8 | **Hệ thống i18n hiện tại** | `frontend/src/lib/i18n/` dùng 9 từ điển TypeScript tĩnh (`common`, `auth`, `marketing`, `dashboard`, `profile`, `resume`, `career`, `portfolio`, `billing`) + cookie `careeros_locale` (`vi` \| `en`). **Chưa lưu `preferred_locale` vào DB user preferences; chưa có `localized_content` & `translation_jobs` bất đồng bộ cho nội dung động tiếng Việt → tiếng Anh.** |
| 9 | **Subscription & Payment Tables** | `subscriptions` (`plan`, `billing_tier`, `status`, `ai_quota_limit`, `bonus_ai_credits`, `expires_at`) & `payments` (`gateway`, `transaction_id`, `idempotency_key`, `amount`, `status`, `retry_count`, `raw_payload`). **Giá 4 gói (`0 / 49k / 99k / 299k`) và 14 cờ `EntitlementsSummary` đang hardcode trong `subscription/quota.py` & `service.py` — chưa quản lý động có phiên bản & phê duyệt 2 bước.** |
| 10 | **Baseline Tests** | Backend: `ruff check .` (`0` lỗi), `pytest -q` (**84/84 passed**), `alembic current` (`013_resume_jd_matches`), `alembic check` sạch. Frontend: `npx tsc --noEmit` (`0` lỗi), `npm run lint` (`0` lỗi/cảnh báo). |

---

## 2. Phân tích Khoảng cách Chi tiết (Gap Matrix: Hiện tại vs `v1.2-CP`)

| ID | Yêu cầu `v1.2-CP` | Hiện trạng Codebase | Mức độ Gap | Hướng xử lý đề xuất |
|---|---|---|---|---|
| **GAP-01** | **RBAC 6 vai trò** (`super_admin`, `platform_operator`, `finance_admin`, `product_admin`, `ai_admin`, `security_auditor`), deny-by-default, scope & MFA step-up (`CP-FR-001`, `CP-FR-002`) | `AuthenticatedUser` chỉ có `role="authenticated"`; chưa có bảng `roles`, `permissions`, `role_permissions`, `role_assignments` | **Critical (P0)** | Migration `014_control_panel_rbac_config` + module `backend/app/modules/admin/` + dependency `require_permission(code, scope)`. |
| **GAP-02** | **Admin Console `/admin` & Append-only Audit** (`CP-FR-001`, `CP-FR-012`) | Chưa có route `/admin`, chưa có `admin_audit_events` (hiện chỉ có `audit_logs` chung, không có trường `before_redacted`/`after_redacted`/scope) | **Critical (P0)** | Tạo `admin_audit_events` (append-only, redacted diff), API `/api/v1/admin/*`, giao diện `/admin` tách biệt có sidebar theo quyền. |
| **GAP-03** | **Dynamic Configuration & Feature Flags** (`CP-FR-011`, `CP-FR-013`) | Feature flags, AI quotas, model routing, payment gateway toggles đang cấu hình qua `.env` / hardcode | **High (P0)** | Bảng `feature_flags`, `config_versions`, `approval_requests`; hỗ trợ version, audit, kill switch & rollback không cần deploy. |
| **GAP-04** | **Plan Catalog Versioning & 2-Step Approval** (`CP-FR-003..005`) | 4 gói (`0 / 49k / 99k / 299k`) & 14 quyền lợi hardcode; chưa có draft → submit → approve (người duyệt ≠ người tạo) → publish → archive | **High (P1)** | Migration `015_plan_entitlements_payments`: bảng `plan_versions`, `plan_entitlements`; seed đúng 4 gói hiện hành (không đổi giá). |
| **GAP-05** | **Quota Anti-Double-Deduction (Concurrency / Retry)** (`CP-FR-006`, `CP-T07`) | `enforce_ai_quota_for_user` đếm `COUNT(ai_usage_logs)` không khóa hàng; gọi đồng thời nhiều request hoặc retry có thể trừ trùng hoặc vượt hạn mức | **High (P1)** | Bổ sung quota ledger/idempotency reservation (`X-Idempotency-Key` + `SELECT ... FOR UPDATE` trên `subscriptions` hoặc bảng reservation). |
| **GAP-06** | **Vietcombank Bank Transfer (P0) & Reconciliation** (`CR-CP-002`, `CP-FR-007..010`) | Chỉ có VNPay & MoMo (đang mở mặc định trên `/billing`); chưa có Vietcombank transfer, chưa có `orders`, `payment_attempts`, `payment_webhook_inbox`, `reconciliation_items` | **Critical (P0)** | Bổ sung Vietcombank Bank Transfer đọc từ secret config (không hardcode STK/chủ TK), sinh mã tham chiếu duy nhất + QR, hàng đợi đối soát 2 bước; tắt mặc định VNPay/MoMo/ZaloPay/Viettel Money qua feature flags (giữ nguyên dữ liệu & webhook đơn cũ). |
| **GAP-07** | **Bilingual Content Engine (`vi` → `en` Async + Versioning)** (`CR-CP-002`) | Nội dung động (Profile, Plan descriptions, Taxonomy labels...) lưu đơn ngữ, chưa có `localized_content` & `translation_jobs`, chưa có trạng thái `pending\|ready\|stale\|failed\|needs_review` | **High (P1)** | Migration `016_bilingual_content_engine`: bảng `localized_content`, `translation_jobs`, `TranslationService` + Celery task + validator chống dịch mã/email/URL/số tiền/tên riêng. |
| **GAP-08** | **Locale Persistence & UI 100% Zero-Hardcode** (Phase 5) | Locale chỉ lưu ở cookie/localStorage, chưa lưu trong `user_profiles`/`users` preferences; một số component Growth vẫn còn ternary `isVi ? "..." : "..."` | **Medium (P2)** | Lưu `preferred_locale` vào DB user preferences, đồng bộ 2 chiều với cookie, rà soát loại bỏ chuỗi hardcode trên các màn hình mới & `/admin`. |
| **GAP-09** | **Master Data Taxonomy Governance** (`CP-FR-014`) | Taxonomy `4 → 14 → 59` là hằng số Python/TS tĩnh; chưa có bảng `taxonomy_aliases` và quản trị label/visibility không phá mã cũ | **Medium (P2)** | Thêm bảng `taxonomy_aliases` & overlay label/visibility trong Phase 3 Admin (CP-3), giữ nguyên 100% mã `industry_*_code`. |
| **GAP-10** | **Điểm cần lưu ý trong tài liệu cũ** | `UAT_AND_DR_RUNBOOK_CP_v1.2.md` & `PRD_CP_v1.2.md` vẫn giữ mục `VNPay/MoMo` ở phần thân MVP cũ trong khi Phụ lục `CR-CP-002` yêu cầu ưu tiên Vietcombank và tắt mặc định VNPay/MoMo cho tới khi có phê duyệt Production | **Low (Doc Clarity)** | Tuân thủ tuyệt đối `CR-CP-002`: không xóa code/lịch sử VNPay/MoMo cũ, chỉ đưa qua adapter + feature flag mặc định `OFF` trên UI checkout mới. |

---

## 3. Rủi ro & Điểm Cần Phê duyệt Trước Khi Triển khai

1. **Bootstrap Super Admin đầu tiên:** Cần xác nhận cơ chế gán quyền `super_admin` ban đầu (khuyến nghị: biến môi trường `BOOTSTRAP_SUPER_ADMIN_EMAIL` chạy qua CLI script nội bộ, tuyệt đối không tạo API tự nâng quyền).
2. **Thông tin tài khoản Vietcombank (P0):** Theo `CR-CP-002`, mã nguồn **tuyệt đối không hardcode** số tài khoản hay tên chủ tài khoản Vietcombank — sẽ đọc từ biến môi trường / secret config (`VCB_BANK_CODE`, `VCB_ACCOUNT_NUMBER`, `VCB_ACCOUNT_NAME`, `VCB_BRANCH`). Khi chưa cấu hình secret ở dev, UI hiển thị trạng thái `Chưa cấu hình tài khoản nhận chuyển khoản` an toàn.
3. **Bật/tắt VNPay & MoMo trên `/billing`:** Khi triển khai Phase 3 (Vietcombank P0), feature flags `payment.gateway.vnpay` và `payment.gateway.momo` sẽ đặt mặc định `false` theo `CR-CP-002` (vẫn giữ nguyên webhook & lịch sử giao dịch cũ). Cần xác nhận giữ Dev Sandbox chỉ dùng trong môi trường `development` cho QA.
4. **Cơ sở xử lý & đồng ý dịch tự động dữ liệu cá nhân:** Theo Mục 8.5, dữ liệu nhạy cảm (CV, lương, phỏng vấn, hồ sơ cá nhân) chỉ kích hoạt dịch tự động sang AI Gateway khi người dùng bật tùy chọn đồng ý (`bilingual_auto_translate_consent`) hoặc cho dữ liệu hệ thống (Plan Catalog, Taxonomy, Master Data).
