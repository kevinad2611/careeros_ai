# BÁO CÁO CHUẨN HÓA CHỨC DANH NGHỀ NGHIỆP & ĐỒNG NHẤT LUỒNG DỮ LIỆU NGƯỜI DÙNG — CONTROL PANEL

- **Dự án:** CareerOS AI
- **Phạm vi:** Backend `career_domain` (`job_roles` + `occupation_roles`), Control Panel `/admin/job-roles`, và toàn bộ luồng người dùng (`/profile`, `/resume`, `/career`, `/portfolio`)
- **Ngày thực hiện:** 2026-12-20
- **Trạng thái nghiệm thu:** **PASS (5/5 kiểm chứng trực tiếp trên Chrome · Backend Ruff & Pytest PASS · Frontend 37/37 trang Build PASS · 0 ESLint warnings/errors)**

---

## 1. Hiện trạng & Vấn đề cốt lõi trước khi chuẩn hóa

1. **Tự do nhập tay (Free-text drift):** Trên `/profile` (`Chức danh hiển thị`, `Vị trí hiện tại`, `Vị trí mục tiêu`), `/resume` (`Vị trí mục tiêu`), và `/career` (`Vị trí hiện tại`, `Vị trí mục tiêu`), toàn bộ đều là ô `<input type="text">` không có chuẩn kiểm soát. Người dùng dễ gõ sai chính tả hoặc dùng từ không thống nhất (`"Giám đốc CNTT"` vs `"Giám đốc IT"` vs `"IT Director"`), gây lệch dữ liệu giữa Hồ sơ, CV ATS, Lộ trình AI và Portfolio.
2. **Thiếu giao diện quản trị Chức danh chuẩn trong Control Panel:** Nhóm `Nghề nghiệp & Master Data` chỉ có `Danh mục Ngành nghề (L1–L3)`, `Nghề nghiệp L4 & Cấp bậc`, `Đồ thị Lộ trình & Pháp lý`, và `Thẩm định & Xuất bản` — chưa có trang quản trị CRUD cho bảng `job_roles` (`Chức danh chuẩn`).
3. **Danh mục `job_roles` mặc định mới chỉ có 5 nhóm nhánh chung:** Chưa có danh mục chức danh thực tế song ngữ VI/EN gắn với từng Nghề L4.

---

## 2. Kiến trúc & Thay đổi đã triển khai (Single Source of Truth)

### 2.1. Backend — Master Data `job_roles` & Admin CRUD API có Audit Log
- **[`backend/app/modules/career_domain/seed_data.py`](../backend/app/modules/career_domain/seed_data.py):**
  - Mở rộng `DEFAULT_JOB_ROLES` với **32 chức danh chuẩn song ngữ VI/EN** đa ngành nghề (IT/OT, Phần mềm, Dữ liệu/AI, Kinh doanh, Marketing, Tài chính/Kế toán, Điều dưỡng, Giáo dục, Ẩm thực, Sản xuất/Vận hành), gắn trực tiếp với các mã Nghề L4 (`occupation_codes`).
- **[`backend/app/modules/career_domain/schemas.py`](../backend/app/modules/career_domain/schemas.py) & [`service.py`](../backend/app/modules/career_domain/service.py):**
  - Bổ sung `ensure_default_job_roles_seeded(db)` tự động seed idempotent các chức danh chuẩn vào bảng `job_roles` và liên kết bảng `occupation_roles` trong PostgreSQL.
  - Nâng cấp `list_job_roles(db, occupation_code=..., career_track=..., search=...)`: trả về `linked_occupation_codes` và tự động sắp xếp các chức danh thuộc Nghề L4 đang chọn lên đầu danh sách.
  - Triển khai đầy đủ Admin CRUD có RBAC (`master_data:read`, `master_data:write`) và `record_admin_audit`: `create_job_role`, `update_job_role`, `delete_job_role` (an toàn FK trên `occupation_roles` và `career_user_positions`).
- **[`backend/app/modules/career_domain/router.py`](../backend/app/modules/career_domain/router.py):**
  - Mở rộng `GET /api/v1/career-domain/job-roles` hỗ trợ lọc theo `occupation_code`, `career_track`, `search`.
  - Bổ sung nhóm API quản trị: `GET /api/v1/admin/job-roles`, `POST /api/v1/admin/job-roles`, `PATCH /api/v1/admin/job-roles/{role_id}`, `DELETE /api/v1/admin/job-roles/{role_id}`.

### 2.2. Enterprise Control Panel — Trang Quản trị Chức danh Chuẩn (`/admin/job-roles`)
- **[`frontend/src/features/admin/components/AdminJobRolesView.tsx`](../frontend/src/features/admin/components/AdminJobRolesView.tsx)** & **[`frontend/src/app/admin/job-roles/page.tsx`](../frontend/src/app/admin/job-roles/page.tsx):**
  - Bảng quản trị đầy đủ: tìm kiếm theo mã/tên VI/EN, lọc theo 5 nhánh phát triển (`IC`, `Quản lý`, `Tay nghề`, `Học thuật`, `Tự doanh`), thêm mới / chỉnh sửa / xóa chức danh chuẩn, gắn trực tiếp nhiều Nghề L4 liên kết, bắt buộc nhập lý do (`reason`) để ghi Audit Log.
- **[`frontend/src/features/admin/components/AdminShell.tsx`](../frontend/src/features/admin/components/AdminShell.tsx):**
  - Bổ sung mục điều hướng **`Chức danh Chuẩn (Roles)`** (`/admin/job-roles`) ngay dưới `Nghề nghiệp L4 & Cấp bậc` trong nhóm `Nghề nghiệp & Master Data`.

### 2.3. Giao diện người dùng — Đồng nhất `StandardizedRoleSelect` xuyên suốt
- **[`frontend/src/features/career-context/StandardizedRoleSelect.tsx`](../frontend/src/features/career-context/StandardizedRoleSelect.tsx)** & **[`hooks.ts`](../frontend/src/features/career-context/hooks.ts):**
  - Component chọn chức danh chuẩn dùng chung (`useJobRolesQuery`), tự động phân nhóm:
    1. **`Chức danh chuẩn theo Nghề L4 đang chọn`** (hiển thị ưu tiên ở trên cùng).
    2. **`Chức danh chuẩn khác trong danh mục`** (toàn bộ danh mục chuẩn từ Control Panel).
  - **An toàn dữ liệu cũ (Zero Data Loss):** Nếu người dùng đã từng lưu chuỗi tự do trước đó (ví dụ `"Giám đốc CNTT"`), dropdown vẫn giữ nguyên giá trị kèm nhãn `"Giá trị cũ — nên chọn chức danh chuẩn"` và cảnh báo nhẹ để người dùng chuyển sang chức danh chuẩn mà không làm mất dữ liệu.
- **Tích hợp đồng bộ trên toàn luồng:**
  - **[`PersonalInfoTab.tsx`](../frontend/src/features/profile/components/PersonalInfoTab.tsx) (`/profile` Bước 1):** Chuẩn hóa cả 3 trường `Chức danh hiển thị` (`#prof-title`), `Vị trí hiện tại` (`#prof-current-role`), và `Vị trí mục tiêu` (`#prof-target-role`). Khi chọn `Vị trí hiện tại`, tự động điền `Chức danh hiển thị` nếu đang trống.
  - **[`ProfileCvGeneratorPanel.tsx`](../frontend/src/features/resume/components/ProfileCvGeneratorPanel.tsx) (`/resume` Bước 1):** Chuẩn hóa `Vị trí mục tiêu` (`#gen-cv-target-role`) đồng bộ với Hồ sơ và Nghề L4.
  - **[`CareerCoachWorkspace.tsx`](../frontend/src/features/career/components/CareerCoachWorkspace.tsx) (`/career`):** Chuẩn hóa `Vị trí hiện tại` (`#career-current-role`) và `Vị trí mục tiêu` (`#career-target-role`) theo đúng danh mục chuẩn.

---

## 3. Kết quả kiểm chứng & Bản đồ mã nguồn

| Hạng mục | Kết quả | Bằng chứng |
|---|---|---|
| **Backend Ruff & Pytest** | **PASS** | `ruff check` PASS · `6/6` tests trong `test_wave1_cross_industry.py` PASS (bao gồm `test_standardized_job_role_admin_crud_and_audit`) |
| **Frontend Typecheck, Lint & Build** | **PASS** | `npx tsc --noEmit` PASS · `npm run lint` PASS (**0 errors, 0 warnings**) · `npm run build` PASS (**37/37 trang**, gồm `/admin/job-roles`) |
| **Live Browser — `/admin/job-roles`** | **PASS** | `GET /api/v1/admin/job-roles [200]` · hiển thị **37 chức danh chuẩn** song ngữ VI/EN + lọc nhánh + tìm kiếm + nút Thêm/Sửa/Xóa |
| **Live Browser — `/profile`, `/resume`, `/career`** | **PASS** | Tất cả các trường `Chức danh hiển thị`, `Vị trí hiện tại`, `Vị trí mục tiêu` đã chuyển sang `StandardizedRoleSelect` với 10 chức danh ưu tiên theo Nghề L4 ở trên cùng, giữ nguyên an toàn giá trị cũ kèm gợi ý chuẩn hóa, **0 lỗi console**, **0 tràn khung ngang** |
| **Bản đồ Graphify** | **UPDATED** | **`7,270 nodes · 19,607 edges · 336 communities`** (`graphify-out/GRAPH_REPORT.md` & `graph.html`) |
