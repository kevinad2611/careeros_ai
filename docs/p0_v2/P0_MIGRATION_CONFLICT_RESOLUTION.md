# P0.5 — MIGRATION CONFLICT RESOLUTION (CRITICAL: `019` COLLISION)

**Ngày lập:** 2026-12-16 | **Alembic Current = Head thực tế:** `018_taxonomy_master_data`

---

## 1. Xác minh Xung đột Migration `019`

Trong quá trình rà soát tài liệu và codebase, phát hiện xung đột trực tiếp số thứ tự migration `019`:

| Nguồn đề xuất | Tên migration đề xuất | Trạng thái trong `backend/alembic/versions/` | Điều kiện kích hoạt theo PRD |
|---|---|---|---|
| **Enterprise Cross-Industry v2.0 (Master Prompt)** | `019_career_occupations_paths` | **CHƯA TỒN TẠI** | Triển khai ngay ở **Wave 1–2** sau khi PO phê duyệt P0. |
| **Phase 10 Group G (`docs/phase10/P10_ORG_FOUNDATION.md`)** | `019_organization_foundation` | **CHƯA TỒN TẠI** (chỉ ở mức Design Only) | Bị khóa cứng (**Deferred**), chỉ mở khóa sau **Decision Gate 3/4 (5.000–10.000 Paying Users)** và đánh giá Nghị định 13/2023/NĐ-CP. |

---

## 2. Phương án Đánh số Chuỗi Migration Không Xung đột (Đề xuất Khuyến nghị)

Vì **Cross-Industry Career Domain v2.0** được triển khai trước, còn **Multi-Organization Foundation** chỉ chạy sau Gate 3/4, giải pháp sạch và an toàn nhất là tách thành chuỗi forward-only tuyến tính (không bao giờ tạo 2 branch head song song):

| Revision ID đề xuất | `down_revision` | Phạm vi bảng / thay đổi | Wave / Giai đoạn |
|---|---|---|---|
| `018_taxonomy_master_data` *(hiện hữu)* | `017_bilingual_content_engine` | 77 taxonomy nodes L1–L3 + aliases | **ĐÃ ÁP DỤNG (Head hiện tại)** |
| **`019_career_occupations_core`** | `018_taxonomy_master_data` | `career_occupations`, `occupation_specializations` (ràng buộc L3), `occupation_sources`, `job_roles`, `job_levels`, `occupation_roles`, `career_user_positions`, thêm cột nullable `career_goal_intent` & `primary_occupation_id` vào `user_profiles` | **Wave 1 (Cross-Industry v2.0)** |
| **`020_career_paths_competencies`** | `019_career_occupations_core` | `skill_rubrics`, `role_skills`, `career_path_versions`, `career_path_nodes`, `career_path_edges`, `transition_requirements`, `regulatory_rules` | **Wave 2 (Career Intelligence)** |
| **`021_career_governance_reviews`** | `020_career_paths_competencies` | `career_data_reviews` (gắn `approval_requests`, ràng buộc `reviewer_id != submitter_id`) + `salary_benchmarks` (có cột `source_url`, `verification_status`) | **Wave 3 (Governance & Salary)** |
| **`022_organization_foundation`** *(đổi từ 019 → 022)* | `021_career_governance_reviews` | 8 bảng Multi-Org trong `P10_ORG_FOUNDATION.md` (`organizations`, `organization_members`, ...) | **Phase 11 (Sau Gate 3/4 — KHÔNG chạy ở v2.0)** |

---

## 3. Chiến lược Rollback & Bảo toàn Dữ liệu
- Toàn bộ `019`, `020`, `021` là **additive-only** (không xóa cột cũ, không đổi kiểu cột cũ, không xóa dữ liệu người dùng).
- Mọi bảng mới đều có `downgrade()` đảo ngược sạch về `018_taxonomy_master_data` mà không làm hỏng `users`, `user_profiles`, `taxonomy_nodes`, `resumes`, `orders`, hay `subscriptions`.
- **STOP GATE:** Không tạo file `019_career_occupations_core.py` cho đến khi PO ký duyệt thứ tự `019 → 020 → 021 → (022 Deferred)` và cập nhật tham chiếu `022` trong `P10_ORG_FOUNDATION.md`.
