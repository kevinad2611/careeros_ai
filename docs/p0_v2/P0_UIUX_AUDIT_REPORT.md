# P0.4 — UI/UX AUDIT REPORT (USER APP & ENTERPRISE CONTROL PANEL)

**Ngày kiểm toán:** 2026-12-16 | **Phạm vi:** 28 routes (`frontend/src/app/**`), `globals.css`, `layout.tsx`, `AdminShell.tsx`, `DashboardShell.tsx`

---

## 1. Đối chiếu Design System Thực tế vs Đề xuất v2.0 (Cần PO Chốt)

| Thuộc tính | Hiện trạng thực tế trong Codebase | Đề xuất trong Master Prompt v2.0 | Khuyến nghị |
|---|---|---|---|
| **Màu thương hiệu Primary** | `#2563EB` (Blue 600 — `frontend/src/app/globals.css:6`), Dark `#3B82F6` | Gợi ý `#4F46E5` (Indigo 600), nhưng nêu rõ *"Ưu tiên giữ màu thương hiệu hiện hữu"* | **Giữ `#2563EB`** để bảo toàn nhận diện thương hiệu & `icon.svg`, hoặc trình PO chốt nếu muốn chuyển `#4F46E5`. |
| **Typography** | `Plus Jakarta Sans` + `JetBrains Mono` (`subsets: ["latin", "vietnamese"]` — `layout.tsx:2,9-19`) | Kiểm tra font thực tế trước khi đề xuất thay thế | **GIỮ NGUYÊN** `Plus Jakarta Sans` + `JetBrains Mono` (hỗ trợ tiếng Việt chuẩn, đọc tốt trên mọi kích thước). |
| **Border & Canvas** | Canvas `#F8FAFC`, Surface `#FFFFFF`, Border `#E2E8F0` | Canvas `#F8FAFC`, Surface `#FFFFFF`, Border `#CBD5E1` | Nâng nhẹ tương phản border input lên `#CBD5E1` để đạt chuẩn WCAG 2.2 AA rõ hơn. |
| **Icons** | Lucide React (`lucide-react`) | Cấm dùng emoji thay icon | Tiếp tục dùng 100% Lucide icons; rà soát xóa mọi emoji nếu còn sót trong chuỗi văn bản. |

---

## 2. Đánh giá Chi tiết Từng Màn hình Ứng dụng Người dùng

| Màn hình | Đường dẫn | Điểm mạnh hiện có | Vấn đề UX / Đa ngành phát hiện (có bằng chứng) | Cần thiết kế lại bằng UI/UX Pro Max? |
|---|---|---|---|---|
| **Register / Onboarding** | `/register` | Form validation rõ, có strength bar | Ép chọn `industry_group_code` (`auth/schemas.ts:31-34`) và lộ `USER_CLASS_OPTIONS` 5 vai trò IT/OT (`auth/schemas.ts:3-9`). | **CÓ (Wave 1 — Ưu tiên cao):** Chuyển sang Step 1 chọn 4 mục tiêu đơn giản. |
| **Dashboard** | `/dashboard` | KPI grid, Quick Start checklist progress bar, Portfolio copy link/QR | Thẻ KPI đầu tiên nhấn mạnh `Điểm ATS gần nhất` — gây khó hiểu cho người lao động tay nghề / phi văn phòng. | **CÓ (Wave 1):** Chuyển sang thẻ **Mức sẵn sàng nghề nghiệp** thích ứng theo nghề + 3 hành động ưu tiên tiếp theo. |
| **Profile Wizard** | `/profile` | Wizard 5 bước chống nhảy bước, Taxonomy search 1 chạm, `BilingualConsentCard` | `LinkedInImportCard` đặt ngay đầu trang (`profile/page.tsx:16`) và `github_url` hiện cho mọi ngành. | **CÓ (Wave 1):** Adaptive Profile Wizard (ẩn/hiện LinkedIn, GitHub, Học vấn theo cấu hình nghề). |
| **Resume Studio** | `/resume` | Luồng 4 bước rõ, lưu lịch sử JD match, đồng bộ ngược về Profile | Thuật ngữ "ATS" lặp dày đặc cho mọi ngành; cần tách rõ 2 nút khởi đầu: *Tạo CV từ hồ sơ* vs *Tôi đã có CV*. | **CÓ (Wave 1):** Đổi nhãn đánh giá thích ứng theo nghề + nâng cấp giao diện 2 lựa chọn khởi đầu. |
| **Career Coach** | `/career` | Lộ trình 12 tháng, Skill Gap, tạo nháp tài liệu | Chưa có chế độ xem đồ thị đa nhánh (IC vs Quản lý vs Chuyển nghề); `presets.ts` còn mẫu IT/OT. | **CÓ (Wave 2):** Bổ sung Career Path Graph + Table View tương đương. |
| **Interview Coach** | `/interview` | Text + Voice Web Speech API + AI Rubric | 4 chế độ cứng (`HR/Technical/Leadership/Voice`) thiên về IT. | **Tinh chỉnh (Wave 2):** Chế độ phỏng vấn cấu hình theo nghề. |
| **Salary / Learning / Analytics / Portfolio** | `/salary`, `/learning`, `/analytics`, `/portfolio` | Đủ chức năng Growth v2.1, gated theo 4 gói | Placeholder IT Manager (`CareerAnalyticsWorkspace.tsx:430`), chưa hiển thị nguồn/độ phủ dữ liệu lương theo nghề. | **Tinh chỉnh (Wave 3):** Hiển thị nguồn dữ liệu & trạng thái sẵn sàng theo nghề. |
| **Billing** | `/billing` | 4 gói rõ ràng, Vietcombank VietQR P0 | Không có vấn đề đa ngành. | **GIỮ NGUYÊN (Keep).** |

---

## 3. Đánh giá Enterprise Control Panel (`/admin/*` — 10 Trang Hiện hữu)

- **Đã tốt:** `AdminShell.tsx` phân quyền RBAC ẩn/hiện menu đúng theo `permissions`, hỗ trợ VI/EN, đã có `/admin/taxonomy`, `/admin/ai-ops`, `/admin/revenue`, `/admin/reconciliations`.
- **Thiếu hụt so với Mục 9 (Cross-Industry v2.0):**
  1. Chưa có các phân hệ quản trị nghề L4: **Career Data Overview**, **Occupation L4 Management**, **Job Roles & Levels**, **Competency Management**, **Career Path Graph Editor (+ Table View)**, **Transition Requirement Builder**, **Review & Publication (2-person approval)**, **Import & Version Management**.
  2. Một số bảng quản trị (`/admin/users`, `/admin/plans`, `/admin/audit`) chưa có Detail Drawer, cảnh báo Unsaved Changes đồng nhất, hay bộ lọc/sắp xếp chuẩn trên mobile (`320px–375px`).
  3. Cần đồng bộ hoàn toàn bộ component bảng, drawer, status badge và keyboard navigation giữa User App và Control Panel bằng UI/UX Pro Max ở Wave 1–3.
