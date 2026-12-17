# CareerOS AI — Control Panel UI/UX Detailed Specification v1.0

**Phiên bản:** 1.0 (PO Approved — 2026-12-16)  
**Design System Thống nhất:** Primary `#4F46E5` (Indigo 600), Primary Subtle `#EEF2FF`, Canvas `#F8FAFC`, Surface `#FFFFFF`, Text Primary `#0F172A`, Text Secondary `#475569`, Border `#CBD5E1`, Success `#166534`, Warning `#92400E`, Danger `#B91C1C`.  
**Typography:** `Plus Jakarta Sans` (UI) + `JetBrains Mono` (mã kỹ thuật, số liệu, ID) — hỗ trợ đầy đủ Latin & Vietnamese.  
**Accessibility:** WCAG 2.2 AA (tương phản văn bản ≥ 4.5:1, keyboard navigation, focus ring rõ, responsive `320px / 375px / 768px / 1024px / 1440px`, không dùng emoji thay icon).

---

## 1. Kiến trúc Điều hướng Control Panel (`AdminShell.tsx`)
Giữ nguyên `AdminShell` phân quyền động theo RBAC (`permissions`), mở rộng nhóm **Quản trị Dữ liệu Nghề nghiệp (Career Governance)** gồm:
1. `/admin/taxonomy` — Taxonomy L1–L3 (đã triển khai ở P9.10).
2. `/admin/occupations` — Occupation L4 Management + Job Roles & Levels *(Wave 1)*.
3. `/admin/career-paths` — Career Path Graph Editor **kèm Table View tương đương** + Competency & Transition Builder *(Wave 2)*.
4. `/admin/career-reviews` — Review & Publication (2-person approval, Publication Readiness Checklist, Version Diff) *(Wave 3)*.

## 2. Chuẩn hành vi UI bắt buộc trên mọi trang Quản trị
- **Search / Filter / Sort / Pagination** đồng nhất.
- **Detail Drawer / Modal** cho xem & chỉnh sửa bản nháp (`draft`), khóa cứng không cho sửa trực tiếp bản `published`.
- **Optimistic Locking:** Gửi kèm `version` khi `PATCH`; trả `409 CONFLICT` với thông báo rõ ràng nếu có người khác vừa cập nhật.
- **Permission-aware Actions:** Ẩn/khóa nút ghi khi thiếu quyền `master_data:write` / `plans:publish`, luôn kiểm tra lại ở Backend.
- **Loading / Empty / Error States** rõ ràng song ngữ VI/EN.
