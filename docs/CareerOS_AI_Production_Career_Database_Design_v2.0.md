# CareerOS AI — Production Career Database Design v2.0

**Phiên bản:** 2.0 (PO Approved at STOP GATE P0 — 2026-12-16)  
**Kiến trúc:** PostgreSQL 17.12 (Supabase) · SQLAlchemy Async · Alembic Forward-Only  
**Chuỗi Migration đã chốt (không xung đột):** `018_taxonomy_master_data` → `019_career_occupations_core` → `020_career_paths_competencies` → `021_career_governance_reviews` → `022_organization_foundation` *(Deferred sau Gate 3/4)*.

---

## 1. Nguyên tắc Thiết kế Cơ sở Dữ liệu Đa ngành
1. **Bảo toàn 100% L1–L3:** Giữ nguyên `taxonomy_nodes` (77 nodes: `4 L1 / 14 L2 / 59 L3`) và `taxonomy_aliases`.
2. **Configuration-Driven:** Không tạo 59 luồng code riêng; mọi quy tắc hiển thị hồ sơ, mẫu CV, rubric đánh giá, kịch bản phỏng vấn, và điều kiện hành nghề được cấu hình theo `career_occupations` (L4).
3. **Tách biệt Vai trò, Cấp bậc & Trạng thái Học vấn/Việc làm:** Sinh viên là `education_status`, KHÔNG phải `job_level`; người chưa có tay nghề không đồng nghĩa thực tập sinh; kỹ thuật viên/chuyên gia có nhánh IC độc lập.
4. **Tính bất biến & Thẩm định:** Dữ liệu `published` là **immutable**; mọi bản ghi seed khởi tạo mang trạng thái `draft` / `unverified` (tuyệt đối không gắn `verified` khi chưa có nguồn `occupation_sources` và phê duyệt 2 người).
5. **Tái sử dụng bảng hiện hữu:** `users`, `user_profiles`, `skills`, `certifications`, `career_roadmaps`, `approval_requests`, `admin_audit_events`, `localized_contents`, `translation_jobs`, `roles`, `permissions`, `role_assignments`.

---

## 2. Đặc tả 3 Wave Migration Additive

### 2.1. Wave 1 — `019_career_occupations_core` (7 bảng + 2 cột nullable)
- `career_occupations`: `id (UUID PK)`, `code (UNIQUE)`, `name_vi`, `name_en`, `summary_vi`, `summary_en`, `status (draft|in_review|published|archived)`, `verification_status (unverified|pending_review|verified)`, `version (INT)`, `profile_config_json (JSONB)`, `rubric_config_json (JSONB)`, `glossary_json (JSONB)`, `is_regulated (BOOL)`, `created_at`, `updated_at`, `deleted_at`.
- `occupation_specializations`: `id (UUID PK)`, `occupation_id (FK)`, `specialization_node_id (FK -> taxonomy_nodes.id, chỉ L3)`, `is_primary (BOOL)`, `UNIQUE (occupation_id, specialization_node_id)`.
- `occupation_sources`: `id (UUID PK)`, `occupation_id (FK)`, `source_framework` (VSCO/ISCO-08/O*NET/Bộ LĐTBXH), `source_code`, `source_url`, `notes`, `verified_at`.
- `job_roles`: `id (UUID PK)`, `code (UNIQUE)`, `name_vi`, `name_en`, `career_track (ic|management|craft|academic|entrepreneurial)`, `description_vi`, `description_en`.
- `job_levels`: `id (UUID PK)`, `code (UNIQUE)`, `name_vi`, `name_en`, `rank_order (SMALLINT)`, `skill_stage (entry_unskilled|skilled_worker|junior|mid|senior|lead|manager|director|executive)`.
- `occupation_roles`: `id (UUID PK)`, `occupation_id (FK)`, `job_role_id (FK)`, `job_level_id (FK)`, `is_entry_point (BOOL)`, `UNIQUE (occupation_id, job_role_id, job_level_id)`.
- `career_user_positions`: `id (UUID PK)`, `user_id (FK -> users.id)`, `occupation_id (FK NULL)`, `job_role_id (FK NULL)`, `job_level_id (FK NULL)`, `custom_title`, `employment_status (unemployed|employed|self_employed|freelance|student)`, `education_status (none|high_school|vocational|student|associate|bachelor|master|doctorate)`, `is_current (BOOL)`, `started_at`, `ended_at`.
- Mở rộng `user_profiles` (zero-downtime): thêm `career_goal_intent VARCHAR(32) NULL` (`find_job|grow_current|switch_career|exploring`) và `primary_occupation_id UUID NULL REFERENCES career_occupations(id) ON DELETE SET NULL`.

### 2.2. Wave 2 — `020_career_paths_competencies` (7 bảng)
- `skill_rubrics`, `role_skills`, `career_path_versions`, `career_path_nodes`, `career_path_edges` (chống chu trình DAG), `transition_requirements`, `regulatory_rules`.

### 2.3. Wave 3 — `021_career_governance_reviews` (2 bảng)
- `career_data_reviews` (liên kết `approval_requests`, ràng buộc `reviewer_id != submitter_id`) và `salary_benchmarks` (có cột `source_name`, `source_url`, `verification_status`, `jurisdiction`).
