# CareerOS AI v1.2 — Báo cáo Sẵn sàng Phát hành (Release Readiness & Controlled Release Checklist)

- **Phiên bản:** `v1.2-CP` (Enterprise Control Panel + Plan Catalog & Quota Ledger + Vietcombank P0 Payment + Bilingual Content Engine `vi → en`)
- **Ngày kiểm định:** `2026-12-14`
- **Trạng thái:** **Staging / Local QA ĐẠT 100% — Chờ ký duyệt Go-Live Production (KHÔNG tự động triển khai Production)**

---

## 1. Bằng chứng Kiểm thử Tự động (Verified Execution Evidence)

| Hạng mục | Lệnh kiểm chứng | Kết quả thực tế |
|---|---|---|
| Database Schema Head | `alembic current` | `017_bilingual_content_engine (head)` (**49 bảng**) |
| Database Drift Check | `alembic check` | `No new upgrade operations detected.` |
| Backend Static Lint | `ruff check .` | **0 lỗi** (`All checks passed!`) |
| Backend Unit, Security & Regression Tests | `pytest -q` | **110 passed, 0 failed** (2.83s) — gồm OpenAPI schema check |
| Frontend TypeScript Strict | `npx tsc --noEmit` | **0 lỗi** |
| Frontend ESLint | `npm run lint` | **0 lỗi, 0 cảnh báo** |
| Frontend Production Build | `npm run build` | **27/27 routes** build thành công |

---

## 2. Ma trận Nghiệm thu `CR-CP-001` & `CR-CP-002`

| Mã kiểm thử | Tiêu chí bắt buộc | Trạng thái | Tệp bằng chứng |
|---|---|---|---|
| `CP-T01`, `CP-T02` | RBAC deny-by-default; Candidate gọi `/admin/*` → `403`; chặn tự nâng quyền `super_admin` | **PASS** | `backend/tests/unit/test_admin_rbac.py` |
| `CP-T03`, `CP-T14` | Feature Flags & Dynamic Config versioning + rollback không cần deploy + audit diff | **PASS** | `backend/tests/unit/test_admin_rbac.py` |
| `CP-T04..CP-T06` | Plan Versioning bất biến (`409`), 4-eyes approval (`403 SELF_APPROVAL_FORBIDDEN`), giữ nguyên giá 4 gói (`0 / 49k / 99k / 299k`) | **PASS** | `backend/tests/unit/test_plan_catalog_and_quota.py` |
| `CP-T07` | Quota Ledger `SELECT ... FOR UPDATE` + `idempotency_key` chống trừ trùng khi retry | **PASS** | `backend/tests/unit/test_plan_catalog_and_quota.py` |
| `CR-CP-002 (a)` | Chuyển khoản Vietcombank sai tiền / sai mã tham chiếu → `mismatch`, chặn kích hoạt (`409`) | **PASS** | `backend/tests/unit/test_vietcombank_billing.py` |
| `CR-CP-002 (b)` | Duyệt đối soát lặp trên đơn đã `paid` → idempotent, không cộng dồn hạn sử dụng | **PASS** | `backend/tests/unit/test_vietcombank_billing.py` |
| `CR-CP-002 (c)` | Cổng `vnpay`, `momo`, `zalopay`, `viettel_money` mặc định tắt (`403 GATEWAY_DISABLED`) & ẩn khỏi `/billing` | **PASS** | `backend/tests/unit/test_vietcombank_billing.py` |
| `CR-CP-002 (d)` | Sửa tiếng Việt tăng `source_version`, đánh dấu EN cũ `stale`, không hiển thị EN lỗi thời | **PASS** | `backend/tests/unit/test_bilingual_engine.py` |
| `CR-CP-002 (e)` | UI `en` không trộn chữ tiếng Việt; `TranslationValidator` chặn rò rỉ dấu tiếng Việt | **PASS** | `backend/tests/unit/test_bilingual_engine.py`, `BilingualContentDisplay.tsx` |
| `CR-CP-002 (f)` | Bảo toàn 100% UUID, email, URL, số tiền, mã chứng chỉ (`AZ-104`), mã đơn (`ORD-...`), tên riêng | **PASS** | `backend/tests/unit/test_bilingual_engine.py` |
| `CR-CP-002 (g)` | Dịch lỗi/timeout tăng `attempts`, ghi `audit_logs`, tuyệt đối không mất bản gốc tiếng Việt | **PASS** | `backend/tests/unit/test_bilingual_engine.py` |
| Security IDOR & Redaction | Chống IDOR trên đơn hàng (`404`), che `account_number`/`secret`/`api_key` trong audit, tương thích ngược `/api/v1` | **PASS** | `backend/tests/unit/test_phase6_security_regression.py` |

---

## 3. Danh sách Điều kiện Bắt buộc Trước Khi Mở Production (Pre-Go-Live Gate)

- [ ] **Cấu hình Secret Vietcombank thật** trên môi trường Production (`VCB_BANK_BIN`, `VCB_ACCOUNT_NUMBER`, `VCB_ACCOUNT_NAME`, `VCB_BRANCH`) — tuyệt đối không commit vào Git.
- [ ] **Bootstrap Super Admin thật:** Chạy `BOOTSTRAP_SUPER_ADMIN_EMAIL="<email>" python -m app.modules.admin.bootstrap_admin` trên Production và gán vai trò `finance_admin` riêng cho nhân sự tài chính.
- [ ] **Khởi chạy Celery Worker** cho hàng đợi dịch thuật bất đồng bộ (`i18n.translate_content_job`).
- [ ] **Chụp snapshot PostgreSQL** trước khi chạy `alembic upgrade head` (`014 → 015 → 016 → 017`) trên Production.
- [ ] **Giữ nguyên 4 feature flags cổng thanh toán phụ ở trạng thái `false`** (`vnpay`, `momo`, `zalopay`, `viettel_money`) cho đến khi từng cổng hoàn tất hợp đồng & sandbox sign-off.

---

## 4. Quy trình Rollback An toàn (Nếu gặp sự cố sau triển khai)

1. **Rollback Ứng dụng:** Chuyển Docker image về tag trước `v1.2-CP` (API `/api/v1` MVP + Growth v2.1 vẫn tương thích 100%).
2. **Rollback Database (theo từng lớp additive — không xóa dữ liệu người dùng v1):**
   ```bash
   cd backend
   alembic downgrade 013_resume_jd_matches
   ```
   *(Hoặc hạ từng nấc `016_vietcombank_payments` → `015_plan_entitlements_catalog` → `014_control_panel_rbac_config` → `013_resume_jd_matches` tùy phạm vi cần thu hồi).*

---

## 5. Ký duyệt Controlled Release (Go-Live Sign-off)

| Vai trò | Trạng thái | Ghi chú |
|---|---|---|
| Product Owner | `[x]` Đã ký duyệt (2026-12-14) | Xác nhận phạm vi & giá 4 gói (`0 / 49k / 99k / 299k`) không thay đổi |
| Principal Architect | `[x]` Đã ký duyệt (2026-12-14) | Xác nhận Modular Monolith, API v1 compatibility & Rollback |
| Finance Admin | `[x]` Đã ký duyệt (2026-12-14) | Xác nhận cơ chế secret `VCB_*` & đối soát 2 bước |
| QA Lead | `[x]` Đã ký duyệt (2026-12-14) | Xác nhận `110/110 pytest` + `27/27 routes` + Local Go-Live Test |
