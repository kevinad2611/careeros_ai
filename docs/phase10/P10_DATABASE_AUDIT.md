# P10.1 — Báo cáo Kiểm toán Database & Alembic (`P10_DATABASE_AUDIT.md`)

- **Chế độ kiểm toán:** Read-Only SQL (`SELECT`) & Read-Only Alembic (`heads`, `current`, `check`, `history`). Tuyệt đối không chạy `upgrade`/`downgrade`.
- **Trạng thái kết nối DB:** **Đã xác minh trực tiếp trên PostgreSQL (Supabase live).**

## 1. Thông số PostgreSQL & Schema Thực tế

| Hạng mục | Kết quả thực tế |
|---|---|
| PostgreSQL Version | `PostgreSQL 17.12 on aarch64-unknown-linux-gnu` *(lưu ý: tài liệu/compose ghi PG 16 — tương thích nhưng cần ghi nhận trong ADR)* |
| Tổng số bảng `public` (`BASE TABLE`) | **52** (**51 bảng domain** khớp `Base.metadata` + **1 bảng `alembic_version`**) |
| Foreign Keys | **67** |
| Check Constraints | **490** |
| Unique Constraints | **29** |
| Indexes (`pg_indexes`) | **145** |

## 2. Xác minh 6 Câu hỏi Bắt buộc về Alembic

| # | Câu hỏi | Kết quả xác minh thực tế |
|---|---|---|
| 1 | Revision `018_taxonomy_master_data` có tồn tại không? | **Có** (`backend/alembic/versions/018_taxonomy_master_data.py`). |
| 2 | Revision `018` có kế thừa `017_bilingual_content_engine` không? | **Có** (`017_bilingual_content_engine -> 018_taxonomy_master_data (head)`). |
| 3 | Database đang ở revision nào? | `018_taxonomy_master_data (head)`. |
| 4 | Có nhiều Alembic heads không? | **Không** — chỉ có 1 head duy nhất (`018_taxonomy_master_data`). |
| 5 | Có migration chưa áp dụng không? | **Không** — `current == head`. |
| 6 | Có schema drift không? | **Không** — `alembic check` trả về `No new upgrade operations detected.` |

## 3. Chuỗi Migration Đầy đủ (`001` → `018`, 18 Revisions tuyến tính)
`001_users` → `002_profiles` → `003_resume` → `004_portfolio` → `005_career` → `006_subscription` → `007_audit` → `008_profile_avatar` → `009_career_taxonomy` → `010_portfolio_language` → `011_tiers_portfolio_analytics` → `012_growth_v21_platform` → `013_resume_jd_matches` → `014_control_panel_rbac_config` → `015_plan_entitlements_catalog` → `016_vietcombank_payments` → `017_bilingual_content_engine` → `018_taxonomy_master_data (head)`.

## 4. Số lượng Bản ghi Thực tế các Bảng Trọng yếu (Read-Only)

| Bảng | Số dòng | Nhận xét kiểm toán |
|---|---|---|
| `users` | `1` | Tài khoản test/admin nội bộ |
| `roles` / `permissions` | `6` / `21` | Khớp 100% ma trận RBAC v1.2 |
| `role_assignments` | `1` | 1 tài khoản `super_admin` |
| `feature_flags` | `7` | `vietcombank=true`, 4 cổng phụ `false` |
| `plan_versions` / `plan_entitlements` | `4` / `48` | Đủ 4 gói `v1 (published)` đúng giá `0/49k/99k/299k` |
| `orders` / `reconciliation_items` | `3` / `3` | Đơn thử nghiệm local |
| `taxonomy_nodes` / `taxonomy_aliases` | `77` / `0` | Đủ 4 L1 + 14 L2 + 59 L3; chưa có alias dữ liệu thực |
| `localized_content` / `translation_jobs` | `0` / `0` | **Chú ý:** Bảng sẵn sàng nhưng chưa có luồng thực tế ghi dữ liệu (xem `P10_BILINGUAL_AUDIT.md`) |
| `admin_audit_events` | `2` | Đã ghi nhận sự kiện bootstrap/quản trị |
