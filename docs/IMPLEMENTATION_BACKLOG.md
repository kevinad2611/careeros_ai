# CareerOS AI v1.2 — Kế hoạch Thực thi Chi tiết (IMPLEMENTATION BACKLOG)

- **Thứ tự bắt buộc:** `Discovery (Phase 0) → RBAC → Admin Console → Dynamic Config/Flags → Plan Management → Entitlements → Vietcombank Payment → Bilingual Engine → UI Localization → QA → Controlled Release`.
- **Nguyên tắc:** Migration cộng thêm (`014+`), không phá vỡ API `/api/v1`, không đổi giá 4 gói hiện hành (`0 / 49k / 99k / 299k`), mỗi hạng mục có Unit + Integration + Security Tests và quy trình Rollback.

---

## Phase 0 — System Discovery *(Hoàn tất)*
- [x] **CP-0.1:** Đọc toàn bộ 8 tài liệu `*_CP_v1.2.md` & kiểm kê 10 hạng mục hệ thống live.
- [x] **CP-0.2:** Chạy baseline tests (`ruff`, `pytest`, `alembic current/check`, `tsc`, `lint`).
- [x] **CP-0.3:** Xuất bản `docs/GAP_REPORT.md`, `docs/IMPLEMENTATION_BACKLOG.md`, `docs/ARCHITECTURE_DECISIONS.md`.

---

## Phase 1 — Enterprise Control Panel (RBAC, Admin Console, Dynamic Config & Audit) *(Hoàn tất)*
- [x] **CP-1.1 — Migration `014_control_panel_rbac_config` & RBAC Core (`CP-FR-001`, `CP-FR-002`, `CP-FR-012`):**
  - Tạo 7 bảng additive: `roles`, `permissions`, `role_permissions`, `role_assignments`, `admin_audit_events`, `feature_flags`, `config_versions`, `approval_requests`.
  - Seed 6 vai trò chuẩn (`super_admin`, `platform_operator`, `finance_admin`, `product_admin`, `ai_admin`, `security_auditor`) và ma trận permission (`resource:action` + `scope`).
  - Triển khai `require_permission(permission_code, scope)` (deny-by-default) + chặn tự nâng quyền + ghi `admin_audit_events` append-only (có redaction).
  - CLI bootstrap `python -m app.modules.admin.bootstrap_admin` (đọc `BOOTSTRAP_SUPER_ADMIN_EMAIL`).
  - *Tests:* Candidate gọi `/admin/*` → `403`; Operator tự gán `super_admin` → `403` + audit; cross-scope → `403`.
- [x] **CP-1.2 — Admin Dashboard, Feature Flags & Dynamic Config APIs (`CP-FR-011`, `CP-FR-013`):**
  - Endpoints `/api/v1/admin`: `GET /me/permissions`, `GET /dashboard/summary`, `GET/POST/PATCH /feature-flags` (+ `POST /feature-flags/{key}/rollback`), `GET/POST /configs` (+ rollback version), `GET /audit-logs`, `GET /users` (phân trang, tìm kiếm, ẩn PII nhạy cảm theo quyền).
  - *Tests:* Bật/tắt flag, rollback version không cần deploy, audit diff before/after.
- [x] **CP-1.3 — Frontend Admin Console `/admin` (WCAG 2.1 AA, VI/EN):**
  - Shell `/admin` tách biệt, sidebar tự lọc theo `GET /api/v1/admin/me/permissions`.
  - Trang Tổng quan (8 KPI vận hành), Feature Flags & Kill Switch (có modal xác nhận & rollback), Người dùng & Phân quyền, Nhật ký quản trị (`Audit Logs` lọc theo actor/action/time).
  - Đủ trạng thái Loading / Empty / Error / Forbidden (`403`).

---

## Phase 2 — Plan Catalog & Centralized Entitlement Engine *(Hoàn tất)*
- [x] **CP-2.1 — Migration `015_plan_entitlements_catalog` (Plan Versioning & Entitlements) (`CP-FR-003..006`):**
  - Tạo bảng `plan_versions`, `plan_entitlements`, `quota_reservations`.
  - Seed 4 gói hiện hành đúng giá đã duyệt (`free` 0đ, `job_hunt_pass` 49.000đ/14d, `monthly_premium` 99.000đ/30d, `professional` 299.000đ/30d) làm phiên bản `v1 (published)`.
  - API `/api/v1/admin/plans`: Tạo nháp, Sửa nháp, Xem trước, `POST /submit`, `POST /approve` (chặn người tạo tự duyệt — 4-eyes principle), `POST /publish`, `POST /archive`. Không cho sửa trực tiếp giá của phiên bản đang có thuê bao dùng.
- [x] **CP-2.2 — Centralized Entitlement Engine & Concurrency-Safe Quota:**
  - Triển khai `catalog/quota_ledger.py` (`reserve_ai_quota_idempotent`, `commit_quota_reservation`, `release_quota_reservation`) dùng `SELECT ... FOR UPDATE` trên `subscriptions` + khóa `idempotency_key` trên `quota_reservations` chống trừ trùng khi retry (`CP-T07`).
- [x] **CP-2.3 — Frontend Admin Plan Wizard 5 bước (`/admin/plans`):**
  - Wizard 5 bước có autosave draft: (1) Thông tin VI/EN & mã gói → (2) Giá & chu kỳ → (3) Quyền lợi & quota → (4) Xem trước đúng giao diện Pricing → (5) Gửi phê duyệt / Duyệt & Publish.

---

## Phase 3 — Vietcombank Payment (P0) & Payment Orchestration *(Hoàn tất)*
- [x] **CP-3.1 — Order, PaymentAttempt, WebhookInbox & Reconciliation Tables (`CP-FR-007..010`, `CR-CP-002`):**
  - Migration `016_vietcombank_payments` tạo 4 bảng additive: `orders`, `payment_attempts`, `payment_webhook_inbox`, `reconciliation_items` (tương thích 100% bảng `payments` lịch sử).
  - State machine chặt: Order `draft → pending → paid | expired | cancelled | refunded | disputed`; PaymentAttempt `initiated → pending → succeeded | failed | expired | refunded | disputed`.
- [x] **CP-3.2 — Vietcombank Bank Transfer Adapter (P0) & Reconciliation Flow:**
  - Đọc thông tin tài khoản Vietcombank từ secret config (`VCB_*`), tuyệt đối không hardcode.
  - Tạo đơn (`POST /api/v1/billing/orders`) sinh mã tham chiếu duy nhất (`COS...`), số tiền cố định từ `plan_versions`, sinh QR chuyển khoản (VietQR payload) khi cấu hình đầy đủ.
  - Đối soát & xác minh hai bước (`GET /api/v1/admin/payment-reconciliations`, `POST .../verify`, `POST .../approve`, `POST .../reject`, `POST /api/v1/admin/orders/{id}/refund` chỉ cho `payments:reconcile` / `payments:refund`): kiểm tra khớp số tiền, mã tham chiếu, người thụ hưởng → kích hoạt entitlement **đúng 1 lần** (idempotent). Không bao giờ chuyển `paid` từ browser redirect hay ảnh chụp.
- [x] **CP-3.3 — Gateway Adapters & Feature Flags (VNPay, MoMo, ZaloPay, Viettel Money):**
  - Bọc `VNPay`, `MoMo`, `ZaloPay`, `Viettel Money` vào `PaymentGatewayAdapter` chuẩn (`create_payment`, `query_status`, `verify_webhook`, `refund`, `reconcile`).
  - Feature flags mặc định: `payment.gateway.vietcombank = true`, còn lại `vnpay / momo / zalopay / viettel_money = false` (chặn checkout `403 GATEWAY_DISABLED`).
- [x] **CP-3.4 — Frontend Checkout Vietcombank (`/billing`) & Admin Reconciliation (`/admin/reconciliations`):**
  - Luồng `/billing`: Chọn gói → Tạo đơn chuyển khoản Vietcombank → Thông tin chuyển khoản + Mã QR + Nút sao chép STK/Nội dung/Số tiền + Nút *Kiểm tra trạng thái* (`Đang chờ đối soát` / `Đã đối soát & kích hoạt` / `Hết hạn`).
  - Trang `/admin/reconciliations`: Duyệt đối soát 2 bước, phát hiện lệch tiền/sai nội dung, từ chối, hoàn tiền có audit.

---

## Phase 4 — Bilingual Content Engine (`vi` → `en` Async + Versioning) *(Hoàn tất)*
- [x] **CP-4.1 — Migration `017_bilingual_content_engine` (`CR-CP-002`):**
  - Bảng `localized_content` (`UNIQUE(entity_type, entity_id, field_name, locale)`) và `translation_jobs` (`pending | ready | stale | failed | needs_review`).
  - Thêm cột `preferred_locale VARCHAR(8) DEFAULT 'vi'` & `bilingual_auto_translate_consent BOOLEAN DEFAULT false` trên `user_profiles`.
- [x] **CP-4.2 — Translation Service, Celery Worker & Translation Validator:**
  - Khi lưu nội dung gốc tiếng Việt: lưu DB ngay → tăng `source_version` → đánh dấu bản EN cũ `stale` → đẩy `translation_job` cho Celery Worker (`i18n.translate_content_job`) gọi AI Gateway.
  - Validator bảo toàn 100% UUID, email, URL, số tiền, mã chứng chỉ, mã ngành nghề, mã kỹ năng, tên riêng, mã giao dịch; lỗi dịch có retry & audit, không bao giờ mất bản gốc tiếng Việt.

---

## Phase 5 — VI/EN User Interface & Locale Persistence *(Hoàn tất)*
- [x] **CP-5.1 — Đồng bộ `preferred_locale` với DB & Chống mất state khi chuyển ngôn ngữ:**
  - Khi đổi `VI ↔ EN`: lưu cookie + cập nhật nền `preferred_locale` vào DB (`PATCH /api/v1/i18n/preferences`) khi đã đăng nhập, không reload trang nên bảo toàn 100% form data, wizard progress, selected plan, payment state.
- [x] **CP-5.2 — Hiển thị nội dung động không trộn ngôn ngữ & dọn hardcode UI:**
  - `BilingualContentDisplay.tsx`: `locale = en` chỉ hiển thị bản `ready` khớp `source_version`; nếu chưa sẵn sàng hiển thị trạng thái chuẩn bằng tiếng Anh (`English translation in progress`), không trộn câu tiếng Việt, hỗ trợ duyệt/sửa EN tại chỗ.
  - Chuẩn hóa từ điển `reconciliations` của `/admin/reconciliations` vào `admin.ts`.

---

## Phase 6 — Security, Regression QA & Controlled Release *(Hoàn tất QA — Chờ ký Go-Live Production)*
- [x] **CP-6.1 — Full Test Matrix (`CP-T01..CP-T16` + `CR-CP-002 (a)-(g)`):**
  - Đã kiểm thử tự động 110/110 bài test (`pytest`), `ruff 0`, `alembic check` sạch (`017`, 49 bảng), `tsc/lint 0`, `next build 27/27 routes` bao phủ RBAC, Plan Versioning/4-eyes, Quota idempotency, Vietcombank sai tiền/sai nội dung/lặp giao dịch/refund, Translation stale/retry/glossary preservation, IDOR & Audit redaction, và Regression MVP + Growth v2.1.
- [x] **CP-6.2 — Controlled Release Checklist & Rollback Verification:**
  - Xuất bản `docs/RELEASE_READINESS_v1.2.md` kèm quy trình rollback từng nấc migration (`017 → 013`), chờ ký duyệt PO / Architect / Finance / QA trước khi mở Production.
