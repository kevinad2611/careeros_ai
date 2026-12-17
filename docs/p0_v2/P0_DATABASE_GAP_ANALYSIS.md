# P0.3 — DATABASE GAP ANALYSIS (LIVE POSTGRESQL 17.12 vs CROSS-INDUSTRY v2.0)

**Nguồn xác minh:** Read-Only Introspection trực tiếp trên PostgreSQL `17.12` (`docs/DATABASE_SCHEMA_CURRENT.md`)  
**Alembic Head hiện tại:** `018_taxonomy_master_data` (`51` bảng nghiệp vụ + `1` `alembic_version`, **0 Schema Drift**)

---

## 1. Hiện trạng Bảng Nghề nghiệp Hiện hữu (Verified)

- `taxonomy_nodes`: **77 bản ghi** đã seed chuẩn (`L1 = 4`, `L2 = 14`, `L3 = 59`), có `parent_id`, `code`, `name_vi`, `name_en`, `is_active`, `version`.
- `taxonomy_aliases`: hỗ trợ tìm nhanh đa ngôn ngữ theo `node_id`.
- `user_profiles`: có `industry_group_code`, `industry_sector_code`, `specialization_code` (lưu mã dạng `VARCHAR(64)` — chưa có `occupation_id`, `career_goal_intent`, `career_stage`, `employment_status`, `education_status`).
- Các bảng tái sử dụng trực tiếp (**KHÔNG nhân đôi**): `users`, `user_profiles`, `skills`, `certifications`, `career_roadmaps`, `roadmap_milestones`, `skill_gaps`, `approval_requests`, `admin_audit_events`, `localized_contents`, `translation_jobs`, `roles`, `permissions`, `role_assignments`.
- **Phát hiện thực tế:** Bảng `salary_benchmarks` **chưa tồn tại** trong database live (chỉ có `salary_reports` và `skill_roi`).

---

## 2. Phân tích Thiếu hụt Bảng cho Mô hình Đa ngành L1–L4 (15 Bảng Mục tiêu)

| # | Bảng đề xuất (v2.0) | Trạng thái hiện tại | Khóa ngoại / Ràng buộc bắt buộc | Wave triển khai đề xuất |
|---|---|---|---|---|
| 1 | `career_occupations` (L4) | **Missing** | `UUID PK`, `code UNIQUE`, `status IN ('draft','in_review','published','archived')`, `version`, `profile_config_json` | **Wave 1 (`019`)** |
| 2 | `occupation_specializations` | **Missing** | FK `occupation_id -> career_occupations.id`, FK `specialization_node_id -> taxonomy_nodes.id` (**chỉ cho phép L3**, check/trigger/service) | **Wave 1 (`019`)** |
| 3 | `occupation_sources` | **Missing** | FK `occupation_id -> career_occupations.id`, lưu nguồn chuẩn (VSCO/ISCO-08/O*NET/Bộ LĐTBXH), `verified_at` | **Wave 1 (`019`)** |
| 4 | `job_roles` | **Missing** | `UUID PK`, `code UNIQUE`, `career_track IN ('ic','management','craft','academic','entrepreneurial')` | **Wave 1 (`019`)** |
| 5 | `job_levels` | **Missing** | `UUID PK`, `code UNIQUE`, `rank_order`, tách biệt hoàn toàn với `education_status` (sinh viên không phải cấp bậc nghề) | **Wave 1 (`019`)** |
| 6 | `occupation_roles` | **Missing** | FK `occupation_id`, FK `job_role_id`, FK `job_level_id`, `UNIQUE (occupation_id, job_role_id, job_level_id)` | **Wave 1 (`019`)** |
| 7 | `career_user_positions` | **Missing** | FK `user_id -> users.id`, FK `occupation_id`, `job_role_id`, `job_level_id`, `employment_status`, `education_status`, `is_current` (giữ lịch sử chuyển nghề không mất dữ liệu) | **Wave 1 (`019`)** |
| 8 | `skill_rubrics` | **Missing** | `UUID PK`, `code UNIQUE`, 4–5 mức năng lực (`rubric_json`), tái sử dụng tên kỹ năng chuẩn | **Wave 2 (`020`)** |
| 9 | `role_skills` | **Missing** | FK `occupation_role_id -> occupation_roles.id`, FK `skill_rubric_id`, `importance ('core'|'optional'|'regulatory')`, `target_level` | **Wave 2 (`020`)** |
| 10 | `career_path_versions` | **Missing** | FK `occupation_id`, `version`, `status ('draft'|'published'|'archived')`, **immutable khi `published`** | **Wave 2 (`020`)** |
| 11 | `career_path_nodes` | **Missing** | FK `path_version_id`, FK `occupation_role_id`, `track_type`, `pos_x`, `pos_y` | **Wave 2 (`020`)** |
| 12 | `career_path_edges` | **Missing** | FK `path_version_id`, `from_node_id`, `to_node_id`, `edge_type ('promotion'|'lateral'|'pivot')`, **chặn chu trình (`no promotion cycles`)** | **Wave 2 (`020`)** |
| 13 | `transition_requirements` | **Missing** | FK `edge_id -> career_path_edges.id`, `min_months`, `required_skills_json`, `required_evidence_json` | **Wave 2 (`020`)** |
| 14 | `regulatory_rules` | **Missing** | FK `occupation_id`, `jurisdiction` (VD: `VN`), `license_name_vi/en`, `issuing_authority`, `verification_status` | **Wave 2 (`020`)** |
| 15 | `career_data_reviews` | **Missing** | FK `approval_request_id -> approval_requests.id`, `entity_type`, `entity_id`, `reviewer_id != submitter_id` (2-person approval), `decision` | **Wave 3 (`021`)** |

## 3. Chiến lược Mở rộng `user_profiles` An toàn (Zero-Downtime)
- Giữ nguyên 100% các cột cũ (`industry_group_code`, `industry_sector_code`, `specialization_code`, `current_role`, `target_role`).
- Chỉ bổ sung cột nullable: `career_goal_intent VARCHAR(32) NULL` (`find_job | grow_current | switch_career | exploring`) và `primary_occupation_id UUID NULL REFERENCES career_occupations(id) ON DELETE SET NULL`.
- **Không** tự đánh dấu `Verified` cho bất kỳ bản ghi nghề nghiệp seed nào khi chưa có nguồn trích dẫn (`occupation_sources`) và quy trình phê duyệt 2 người (`career_data_reviews`).
