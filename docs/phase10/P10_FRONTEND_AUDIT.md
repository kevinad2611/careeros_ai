# P10.1 — Báo cáo Kiểm toán Frontend & Routes (`P10_FRONTEND_AUDIT.md`)

- **Framework:** Next.js `15.5.29` (App Router) · React `19.1.0` · TypeScript `5.8.3`
- **Bằng chứng Build:** `npm run build` (`BUILD_EXIT=0`, `Compiling 4.1s`, `Generating static pages (28/28)`).

## 1. Giải thích Chênh lệch Số lượng Routes (`20` → `25` → `26` → `27` → `28`)
- **26 tệp `page.tsx` thực tế** trong `frontend/src/app/` (không tính lặp URL động của `/p/[slug]`).
- **`next build` hiển thị 27 dòng trong bảng Route:** gồm **26 `page.tsx`** + **`/_not-found`**.
- **`next build` báo `Generating static pages (28/28)`:** gồm 27 route nêu trên + 1 trang lỗi nội bộ Next.js.
- Lịch sử tăng dần khớp tuyệt đối với tiến độ dự án: `20` (MVP+Growth) → `25` (Phase 1: +5 `/admin/*`) → `26` (Phase 2: +`/admin/plans`) → `27` (Phase 3: +`/admin/reconciliations`) → `28` (P9.10: +`/admin/taxonomy`).

## 2. Bảng Kiểm kê 26 App Router Pages

| Nhóm | Route Path | Auth | RBAC Permission | API Phụ thuộc chính | VI/EN | Trạng thái |
|---|---|---|---|---|---|---|
| Public | `/` | Không | — | — | Có | Implemented *(còn chuỗi mô tả cũ nhắc VNPay/MoMo)* |
| Public | `/p/[slug]` | Không | — | `GET /portfolio/public/{slug}` | Có | Implemented |
| Auth | `/login`, `/register`, `/forgot-password`, `/verify-email` | Không | — | `/auth/*`, `/users/career-taxonomy` | Có | Implemented |
| Core App | `/dashboard` | JWT | — | `/users/profile`, `/resume`, `/career`, `/portfolio`, `/subscription/status` | Có | Implemented |
| Core App | `/profile` | JWT | — | `/users/profile`, `/users/career-taxonomy`, `/linkedin/*` | Có | Implemented (Wizard 5 bước) |
| Core App | `/resume` | JWT | — | `/resume/*` | Có | Implemented (Luồng 4 bước + JD Sync) |
| Core App | `/career` | JWT | — | `/career/*` | Có | Implemented |
| Core App | `/portfolio` | JWT | — | `/portfolio/*` | Có | Implemented |
| Core App | `/billing`, `/billing/result` | JWT | — | `/subscription/status`, `/billing/{gateways,orders}` | Có | Implemented (Vietcombank P0) |
| Growth | `/interview`, `/salary`, `/learning`, `/analytics`, `/referral` | JWT | — | `/interview/*`, `/salary/*`, `/learning/*`, `/analytics/*`, `/referral/*` | Có | Implemented |
| Admin | `/admin` | JWT | `admin.dashboard:read` | `/admin/me/permissions`, `/admin/dashboard/summary` | Có | Implemented |
| Admin | `/admin/plans` | JWT | `plans:read` / `write` / `approve` / `publish` | `/admin/plans/*` | Có | Implemented (Wizard 5 bước) |
| Admin | `/admin/reconciliations` | JWT | `payments:read` / `reconcile` / `refund` | `/admin/payment-reconciliations/*`, `/admin/orders/{id}/refund` | Có | Implemented |
| Admin | `/admin/taxonomy` | JWT | `master_data:read` / `write` | `/admin/taxonomy/*` | Có | Implemented (Master-Detail 2 cột) |
| Admin | `/admin/flags` | JWT | `feature_flags:read` / `write` | `/admin/feature-flags/*` | Có | Implemented |
| Admin | `/admin/configs` | JWT | `configs:read` / `write` | `/admin/configs/*` | Có | Implemented |
| Admin | `/admin/users` | JWT | `users:read`, `rbac.roles:assign` | `/admin/users`, `/admin/roles`, `/admin/role-assignments` | Có | Implemented |
| Admin | `/admin/audit` | JWT | `audit_logs:read` | `/admin/audit-logs` | Có | Implemented |

## 3. Nhận xét & Hạn chế Frontend
- **Responsive & WCAG:** Thiết kế responsive (mobile drawer + grid thích ứng), `LanguageSwitcher` dùng `aria-pressed` & `role="group"`, chưa có báo cáo kiểm định tự động `axe-core` hoặc Playwright E2E full-route (chuyển sang `P10.6`).
- **Tích hợp `BilingualContentDisplay`:** Component đã tạo tại `frontend/src/components/shared/BilingualContentDisplay.tsx` nhưng **chưa được gắn vào trang người dùng nào** (xem `P10_BILINGUAL_AUDIT.md`).
