# CareerOS AI — Control Panel Review & UI/UX Implementation Plan v1.0

**Phiên bản:** 1.0 (PO Approved — 2026-12-16)  
**Công cụ hỗ trợ thiết kế:** `ui-ux-pro-max-cli` (`v2.15.0`, MIT) + `Superpowers` plugin.

---

## 1. Lộ trình Đồng bộ Design System & Control Panel

| Giai đoạn | Hạng mục triển khai | Tiêu chí Nghiệm thu |
|---|---|---|
| **Wave 1** | Chuyển semantic tokens `globals.css` & `icon.svg` sang Primary `#4F46E5`, Border `#CBD5E1`, Contrast WCAG 2.2 AA; xây dựng `/admin/occupations` (L4 Draft CRUD, Roles/Levels, Search/Filter, Optimistic Locking); đồng bộ `/register`, `/dashboard`, `/profile`, `/resume`. | `tsc --noEmit` = 0, `next lint` = 0, `next build` PASS, không lộ IT/OT hardcoded. |
| **Wave 2** | Xây dựng Career Path Graph Editor **có Table View tương đương**, Competency Rubrics & Transition Requirement Builder; nâng cấp `/career`, `/interview`, `/learning`. | Kiểm thử DAG không chu trình, keyboard navigation trên Table View. |
| **Wave 3** | Xây dựng trang Review & Publication (2-person approval, version diff, publication readiness checklist) & Import/Version Management; nâng cấp `/salary`, `/analytics`, `/portfolio`. | Người tạo không tự duyệt được (`403`), không xuất bản dữ liệu `unverified`. |
| **Wave 4** | Responsive visual & WCAG 2.2 AA audit tại `320px, 375px, 768px, 1024px, 1440px` + Playwright E2E 7 persona song ngữ VI/EN. | 0 lỗi console, 0 trộn ngôn ngữ VI/EN, đạt toàn bộ regression gates. |
