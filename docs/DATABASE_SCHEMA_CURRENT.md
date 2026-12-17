# CAREEROS AI — CẤU TRÚC DATABASE HIỆN TẠI (LIVE POSTGRESQL SCHEMA)

- **Thời điểm trích xuất:** `2026-12-16 01:01 UTC` (Read-Only Introspection từ PostgreSQL live)
- **PostgreSQL Version:** `PostgreSQL 17.12 on aarch64-unknown-linux-gnu, compiled by gcc (GCC) 15.2.0, 64-bit`
- **Alembic Current Revision:** `018_taxonomy_master_data` (Head duy nhất, `18` migrations)
- **Tổng số bảng trong schema `public`:** **52** (51 bảng nghiệp vụ + 1 bảng `alembic_version`)
- **Tổng số cột:** **592** · **Foreign Keys:** **67** · **Unique Constraints:** **29** · **Check Constraints:** **29** · **Indexes:** **145**
- **Đối soát ORM (`Base.metadata`) vs Live DB:** ORM=51 bảng · Chỉ có trên Live=Không · Chỉ có trong ORM=Không

## 1. Chuỗi Alembic Migrations (`001` → `018`)
- `001_users.py`
- `002_profiles.py`
- `003_resume.py`
- `004_portfolio.py`
- `005_career.py`
- `006_subscription.py`
- `007_audit.py`
- `008_profile_avatar.py`
- `009_career_taxonomy.py`
- `010_portfolio_language.py`
- `011_tiers_portfolio_analytics.py`
- `012_growth_v21_platform.py`
- `013_resume_jd_matches.py`
- `014_control_panel_rbac_config.py`
- `015_plan_entitlements_catalog.py`
- `016_vietcombank_payment_orchestration.py`
- `017_bilingual_content_engine.py`
- `018_taxonomy_master_data.py`

## 2. Danh mục Tổng quan 52 Bảng (`public`)

| # | Tên bảng | Số cột | PK | FKs | Uniques | Checks | Indexes |
|---|---|---:|---|---:|---:|---:|---:|
| 1 | `admin_audit_events` | 15 | `id` | 1 | 0 | 0 | 3 |
| 2 | `ai_usage_logs` | 16 | `id` | 1 | 0 | 0 | 4 |
| 3 | `alembic_version` | 1 | `version_num` | 0 | 0 | 0 | 1 |
| 4 | `analytics_events` | 8 | `id` | 1 | 0 | 0 | 3 |
| 5 | `approval_requests` | 12 | `id` | 2 | 0 | 1 | 2 |
| 6 | `audit_logs` | 9 | `id` | 1 | 0 | 0 | 3 |
| 7 | `career_goals` | 10 | `id` | 1 | 0 | 0 | 2 |
| 8 | `career_health_scores` | 7 | `id` | 1 | 0 | 0 | 2 |
| 9 | `career_roadmaps` | 11 | `id` | 2 | 0 | 0 | 2 |
| 10 | `certifications` | 9 | `id` | 1 | 0 | 0 | 2 |
| 11 | `config_versions` | 9 | `id` | 1 | 1 | 1 | 3 |
| 12 | `cover_letters` | 12 | `id` | 2 | 0 | 0 | 2 |
| 13 | `educations` | 9 | `id` | 1 | 0 | 0 | 2 |
| 14 | `experiences` | 11 | `id` | 1 | 0 | 0 | 2 |
| 15 | `feature_flags` | 12 | `id` | 1 | 1 | 1 | 2 |
| 16 | `interview_answers` | 12 | `id` | 2 | 0 | 0 | 2 |
| 17 | `interview_questions` | 8 | `id` | 1 | 0 | 0 | 2 |
| 18 | `interview_sessions` | 14 | `id` | 1 | 0 | 0 | 2 |
| 19 | `learning_items` | 15 | `id` | 1 | 0 | 0 | 2 |
| 20 | `learning_plans` | 7 | `id` | 1 | 0 | 0 | 2 |
| 21 | `linkedin_imports` | 10 | `id` | 1 | 0 | 0 | 2 |
| 22 | `localized_content` | 11 | `id` | 0 | 1 | 2 | 3 |
| 23 | `orders` | 14 | `id` | 2 | 2 | 2 | 5 |
| 24 | `payment_attempts` | 12 | `id` | 1 | 1 | 1 | 3 |
| 25 | `payment_webhook_inbox` | 10 | `id` | 0 | 1 | 1 | 3 |
| 26 | `payments` | 14 | `id` | 2 | 2 | 0 | 5 |
| 27 | `permissions` | 7 | `id` | 0 | 1 | 1 | 2 |
| 28 | `plan_entitlements` | 8 | `id` | 1 | 1 | 0 | 3 |
| 29 | `plan_versions` | 24 | `id` | 3 | 1 | 4 | 3 |
| 30 | `portfolios` | 19 | `id` | 2 | 1 | 1 | 6 |
| 31 | `quota_reservations` | 9 | `id` | 1 | 1 | 1 | 3 |
| 32 | `reconciliation_items` | 18 | `id` | 4 | 1 | 1 | 4 |
| 33 | `referral_accounts` | 7 | `id` | 1 | 2 | 0 | 4 |
| 34 | `referrals` | 9 | `id` | 2 | 1 | 0 | 3 |
| 35 | `resume_analysis` | 13 | `id` | 2 | 0 | 1 | 3 |
| 36 | `resume_jd_matches` | 15 | `id` | 2 | 0 | 1 | 3 |
| 37 | `resume_jd_suggestions` | 17 | `id` | 2 | 0 | 1 | 2 |
| 38 | `resumes` | 13 | `id` | 1 | 0 | 0 | 2 |
| 39 | `role_assignments` | 10 | `id` | 3 | 0 | 1 | 2 |
| 40 | `role_permissions` | 4 | `id` | 2 | 1 | 0 | 3 |
| 41 | `roles` | 8 | `id` | 0 | 1 | 0 | 2 |
| 42 | `salary_reports` | 17 | `id` | 1 | 0 | 0 | 2 |
| 43 | `skill_gaps` | 11 | `id` | 2 | 0 | 1 | 2 |
| 44 | `skill_roi_items` | 9 | `id` | 1 | 0 | 0 | 2 |
| 45 | `skills` | 5 | `id` | 0 | 2 | 0 | 4 |
| 46 | `subscriptions` | 11 | `id` | 1 | 1 | 1 | 3 |
| 47 | `taxonomy_aliases` | 9 | `id` | 2 | 1 | 0 | 3 |
| 48 | `taxonomy_nodes` | 16 | `id` | 1 | 1 | 2 | 4 |
| 49 | `translation_jobs` | 17 | `id` | 1 | 0 | 3 | 3 |
| 50 | `user_profiles` | 19 | `id` | 1 | 1 | 1 | 3 |
| 51 | `user_skills` | 7 | `id` | 2 | 1 | 0 | 3 |
| 52 | `users` | 12 | `id` | 0 | 2 | 0 | 5 |

## 3. Chi tiết Cấu trúc Từng Bảng

### `admin_audit_events`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `actor_id` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `actor_email` | `VARCHAR(255)` | YES | — | — |
| `actor_roles` | `JSONB` | NO | `'[]'::jsonb` | — |
| `action` | `VARCHAR(80)` | NO | — | — |
| `resource_type` | `VARCHAR(48)` | NO | — | — |
| `resource_id` | `VARCHAR(120)` | YES | — | — |
| `scope_type` | `VARCHAR(24)` | NO | `'platform'::character varying` | — |
| `scope_id` | `UUID` | YES | — | — |
| `before_redacted` | `JSONB` | YES | — | — |
| `after_redacted` | `JSONB` | YES | — | — |
| `reason` | `TEXT` | YES | — | — |
| `ip_address` | `VARCHAR(64)` | YES | — | — |
| `user_agent` | `VARCHAR(300)` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_admin_audit_action_created`: `CREATE INDEX idx_admin_audit_action_created ON public.admin_audit_events USING btree (action, created_at)`
- `idx_admin_audit_actor_created`: `CREATE INDEX idx_admin_audit_actor_created ON public.admin_audit_events USING btree (actor_id, created_at)`

### `ai_usage_logs`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `feature` | `VARCHAR(48)` | NO | — | — |
| `provider` | `VARCHAR(32)` | NO | — | — |
| `model` | `VARCHAR(64)` | NO | — | — |
| `fallback_used` | `BOOLEAN` | NO | `false` | — |
| `tokens` | `INTEGER` | NO | `0` | — |
| `prompt_tokens` | `INTEGER` | NO | `0` | — |
| `completion_tokens` | `INTEGER` | NO | `0` | — |
| `cost` | `NUMERIC(10,6)` | NO | `0` | — |
| `latency_ms` | `INTEGER` | NO | — | — |
| `status` | `VARCHAR(24)` | NO | — | — |
| `billing_month` | `VARCHAR(7)` | NO | — | — |
| `error_code` | `VARCHAR(64)` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `billable` | `BOOLEAN` | NO | `true` | — |

**Indexes (ngoài PK):**
- `idx_ai_usage_created`: `CREATE INDEX idx_ai_usage_created ON public.ai_usage_logs USING btree (created_at)`
- `idx_ai_usage_user_month_billable`: `CREATE INDEX idx_ai_usage_user_month_billable ON public.ai_usage_logs USING btree (user_id, billing_month, status, billable)`
- `idx_ai_usage_user_month_status`: `CREATE INDEX idx_ai_usage_user_month_status ON public.ai_usage_logs USING btree (user_id, billing_month, status)`

### `alembic_version`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `version_num` | `VARCHAR(32)` | NO | — | PK |

**Indexes (ngoài PK):**
- `alembic_version_pkc`: `CREATE UNIQUE INDEX alembic_version_pkc ON public.alembic_version USING btree (version_num)`

### `analytics_events`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `event_name` | `VARCHAR(64)` | NO | — | — |
| `session_id` | `VARCHAR(64)` | YES | — | — |
| `context` | `VARCHAR(64)` | NO | `'platform'::character varying` | — |
| `event_metadata` | `JSONB` | NO | `'{}'::jsonb` | — |
| `event_month` | `VARCHAR(7)` | NO | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_analytics_events_name_created`: `CREATE INDEX idx_analytics_events_name_created ON public.analytics_events USING btree (event_name, created_at)`
- `idx_analytics_events_user_month`: `CREATE INDEX idx_analytics_events_user_month ON public.analytics_events USING btree (user_id, event_month)`

### `approval_requests`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `request_type` | `VARCHAR(48)` | NO | — | — |
| `resource_type` | `VARCHAR(48)` | NO | — | — |
| `resource_id` | `VARCHAR(120)` | NO | — | — |
| `payload` | `JSONB` | NO | `'{}'::jsonb` | — |
| `status` | `VARCHAR(24)` | NO | `'pending'::character varying` | — |
| `requested_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `reviewed_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `review_note` | `TEXT` | YES | — | — |
| `reviewed_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Check Constraints:**
- `ck_approval_requests_status`: `CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'approved'::character varying, 'rejected'::character varying, 'cancelled'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_approval_requests_status_created`: `CREATE INDEX idx_approval_requests_status_created ON public.approval_requests USING btree (status, created_at)`

### `audit_logs`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `action` | `VARCHAR(80)` | NO | — | — |
| `resource_type` | `VARCHAR(48)` | NO | — | — |
| `resource_id` | `UUID` | YES | — | — |
| `ip_address` | `INET` | YES | — | — |
| `user_agent` | `VARCHAR(300)` | YES | — | — |
| `metadata` | `JSONB` | NO | `'{}'::jsonb` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_audit_logs_action_created`: `CREATE INDEX idx_audit_logs_action_created ON public.audit_logs USING btree (action, created_at)`
- `idx_audit_logs_user_created`: `CREATE INDEX idx_audit_logs_user_created ON public.audit_logs USING btree (user_id, created_at)`

### `career_goals`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `title` | `VARCHAR(200)` | NO | — | — |
| `category` | `VARCHAR(32)` | NO | — | — |
| `target_metric` | `VARCHAR(120)` | YES | — | — |
| `target_date` | `DATE` | YES | — | — |
| `progress_pct` | `SMALLINT` | NO | `0` | — |
| `status` | `VARCHAR(24)` | NO | `'active'::character varying` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_career_goals_user_status`: `CREATE INDEX idx_career_goals_user_status ON public.career_goals USING btree (user_id, status)`

### `career_health_scores`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `health_score` | `SMALLINT` | NO | — | — |
| `success_score` | `SMALLINT` | NO | — | — |
| `health_breakdown` | `JSONB` | NO | — | — |
| `success_breakdown` | `JSONB` | NO | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_career_health_user_created`: `CREATE INDEX idx_career_health_user_created ON public.career_health_scores USING btree (user_id, created_at)`

### `career_roadmaps`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `resume_id` | `UUID` | YES | — | FK → `resumes.id` (ON DELETE SET NULL) |
| `current_role` | `VARCHAR(120)` | NO | — | — |
| `target_role` | `VARCHAR(120)` | NO | — | — |
| `duration_months` | `SMALLINT` | NO | `12` | — |
| `roadmap` | `JSONB` | NO | — | — |
| `certification_suggestions` | `JSONB` | NO | `'[]'::jsonb` | — |
| `model_used` | `VARCHAR(64)` | NO | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_career_roadmaps_user_created`: `CREATE INDEX idx_career_roadmaps_user_created ON public.career_roadmaps USING btree (user_id, created_at)`

### `certifications`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `name` | `VARCHAR(200)` | NO | — | — |
| `issuer` | `VARCHAR(150)` | NO | — | — |
| `issue_date` | `DATE` | YES | — | — |
| `expiry_date` | `DATE` | YES | — | — |
| `credential_url` | `VARCHAR(500)` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_certifications_user_id`: `CREATE INDEX idx_certifications_user_id ON public.certifications USING btree (user_id)`

### `config_versions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `config_key` | `VARCHAR(100)` | NO | — | — |
| `category` | `VARCHAR(32)` | NO | — | — |
| `version` | `INTEGER` | NO | `1` | — |
| `value_json` | `JSONB` | NO | `'{}'::jsonb` | — |
| `is_active` | `BOOLEAN` | NO | `true` | — |
| `change_reason` | `TEXT` | YES | — | — |
| `created_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `uq_config_versions_key_ver` (`config_key, version`)

**Check Constraints:**
- `ck_config_versions_category`: `CHECK (((category)::text = ANY ((ARRAY['ai_quotas'::character varying, 'model_routing'::character varying, 'payment'::character varying, 'notification'::character varying, 'master_data'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_config_versions_key_active`: `CREATE INDEX idx_config_versions_key_active ON public.config_versions USING btree (config_key, is_active)`
- `uq_config_versions_key_ver`: `CREATE UNIQUE INDEX uq_config_versions_key_ver ON public.config_versions USING btree (config_key, version)`

### `cover_letters`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `resume_id` | `UUID` | YES | — | FK → `resumes.id` (ON DELETE SET NULL) |
| `company_name` | `VARCHAR(160)` | NO | — | — |
| `job_title` | `VARCHAR(160)` | NO | — | — |
| `tone` | `VARCHAR(32)` | NO | `'professional'::character varying` | — |
| `language` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `subject_line` | `VARCHAR(220)` | NO | — | — |
| `content_markdown` | `TEXT` | NO | — | — |
| `key_highlights` | `JSONB` | NO | — | — |
| `model_used` | `VARCHAR(64)` | NO | `'claude'::character varying` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_cover_letters_user_created`: `CREATE INDEX idx_cover_letters_user_created ON public.cover_letters USING btree (user_id, created_at)`

### `educations`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `institution` | `VARCHAR(200)` | NO | — | — |
| `degree` | `VARCHAR(120)` | NO | — | — |
| `field_of_study` | `VARCHAR(150)` | YES | — | — |
| `start_year` | `SMALLINT` | YES | — | — |
| `end_year` | `SMALLINT` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_educations_user_id`: `CREATE INDEX idx_educations_user_id ON public.educations USING btree (user_id)`

### `experiences`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `company` | `VARCHAR(150)` | NO | — | — |
| `position` | `VARCHAR(150)` | NO | — | — |
| `start_date` | `DATE` | NO | — | — |
| `end_date` | `DATE` | YES | — | — |
| `is_current` | `BOOLEAN` | NO | `false` | — |
| `description` | `TEXT` | YES | — | — |
| `sort_order` | `SMALLINT` | NO | `0` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_experiences_user_id`: `CREATE INDEX idx_experiences_user_id ON public.experiences USING btree (user_id, start_date)`

### `feature_flags`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `key` | `VARCHAR(100)` | NO | — | — |
| `name_vi` | `VARCHAR(160)` | NO | — | — |
| `name_en` | `VARCHAR(160)` | NO | — | — |
| `description` | `TEXT` | YES | — | — |
| `is_enabled` | `BOOLEAN` | NO | `false` | — |
| `scope_type` | `VARCHAR(24)` | NO | `'platform'::character varying` | — |
| `version` | `INTEGER` | NO | `1` | — |
| `previous_state` | `JSONB` | YES | — | — |
| `updated_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `feature_flags_key_key` (`key`)

**Check Constraints:**
- `ck_feature_flags_scope_type`: `CHECK (((scope_type)::text = ANY ((ARRAY['platform'::character varying, 'organization'::character varying, 'resource'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `feature_flags_key_key`: `CREATE UNIQUE INDEX feature_flags_key_key ON public.feature_flags USING btree (key)`

### `interview_answers`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `session_id` | `UUID` | NO | — | FK → `interview_sessions.id` (ON DELETE CASCADE) |
| `question_id` | `UUID` | NO | — | FK → `interview_questions.id` (ON DELETE CASCADE) |
| `answer_text` | `TEXT` | NO | — | — |
| `input_mode` | `VARCHAR(16)` | NO | `'text'::character varying` | — |
| `score` | `SMALLINT` | NO | — | — |
| `rubric_scores` | `JSONB` | NO | — | — |
| `strengths` | `JSONB` | NO | — | — |
| `improvements` | `JSONB` | NO | — | — |
| `ideal_answer` | `TEXT` | NO | — | — |
| `model_used` | `VARCHAR(64)` | NO | `'claude'::character varying` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_interview_answers_session`: `CREATE INDEX idx_interview_answers_session ON public.interview_answers USING btree (session_id)`

### `interview_questions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `session_id` | `UUID` | NO | — | FK → `interview_sessions.id` (ON DELETE CASCADE) |
| `order_index` | `SMALLINT` | NO | — | — |
| `category` | `VARCHAR(64)` | NO | — | — |
| `question_text` | `TEXT` | NO | — | — |
| `expected_competency` | `VARCHAR(160)` | NO | — | — |
| `sample_outline` | `TEXT` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_interview_questions_session`: `CREATE INDEX idx_interview_questions_session ON public.interview_questions USING btree (session_id, order_index)`

### `interview_sessions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `target_role` | `VARCHAR(160)` | NO | — | — |
| `interview_type` | `VARCHAR(32)` | NO | — | — |
| `difficulty` | `VARCHAR(24)` | NO | `'mid'::character varying` | — |
| `language` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `status` | `VARCHAR(24)` | NO | `'in_progress'::character varying` | — |
| `overall_score` | `SMALLINT` | YES | — | — |
| `improvement_plan` | `JSONB` | YES | — | — |
| `model_used` | `VARCHAR(64)` | NO | `'gpt-5'::character varying` | — |
| `completed_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `deleted_at` | `TIMESTAMPTZ` | YES | — | — |

**Indexes (ngoài PK):**
- `idx_interview_sessions_user_created`: `CREATE INDEX idx_interview_sessions_user_created ON public.interview_sessions USING btree (user_id, created_at)`

### `learning_items`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `plan_id` | `UUID` | NO | — | FK → `learning_plans.id` (ON DELETE CASCADE) |
| `user_id` | `UUID` | NO | — | — |
| `item_type` | `VARCHAR(24)` | NO | — | — |
| `title` | `VARCHAR(220)` | NO | — | — |
| `provider` | `VARCHAR(80)` | NO | — | — |
| `target_skill` | `VARCHAR(120)` | NO | — | — |
| `difficulty` | `VARCHAR(24)` | NO | — | — |
| `estimated_hours` | `SMALLINT` | NO | — | — |
| `url` | `VARCHAR(500)` | NO | — | — |
| `rationale` | `TEXT` | NO | — | — |
| `status` | `VARCHAR(24)` | NO | `'todo'::character varying` | — |
| `click_count` | `INTEGER` | NO | `0` | — |
| `completed_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_learning_items_plan`: `CREATE INDEX idx_learning_items_plan ON public.learning_items USING btree (plan_id)`

### `learning_plans`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `target_role` | `VARCHAR(160)` | NO | — | — |
| `language` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `summary` | `TEXT` | NO | — | — |
| `model_used` | `VARCHAR(64)` | NO | `'gemini'::character varying` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_learning_plans_user_created`: `CREATE INDEX idx_learning_plans_user_created ON public.learning_plans USING btree (user_id, created_at)`

### `linkedin_imports`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `source_type` | `VARCHAR(24)` | NO | — | — |
| `linkedin_url` | `VARCHAR(500)` | YES | — | — |
| `raw_char_count` | `INTEGER` | NO | `0` | — |
| `normalized_data` | `JSONB` | NO | — | — |
| `diff_summary` | `JSONB` | NO | — | — |
| `status` | `VARCHAR(24)` | NO | `'pending_sync'::character varying` | — |
| `synced_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_linkedin_imports_user_created`: `CREATE INDEX idx_linkedin_imports_user_created ON public.linkedin_imports USING btree (user_id, created_at)`

### `localized_content`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `entity_type` | `VARCHAR(48)` | NO | — | — |
| `entity_id` | `UUID` | NO | — | — |
| `field_name` | `VARCHAR(64)` | NO | — | — |
| `locale` | `VARCHAR(8)` | NO | — | — |
| `value` | `TEXT` | NO | — | — |
| `source_version` | `INTEGER` | NO | `1` | — |
| `translation_status` | `VARCHAR(24)` | NO | `'ready'::character varying` | — |
| `reviewed_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `uq_localized_content_entity_field_locale` (`entity_type, entity_id, field_name, locale`)

**Check Constraints:**
- `ck_localized_content_locale`: `CHECK (((locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))`
- `ck_localized_content_status`: `CHECK (((translation_status)::text = ANY ((ARRAY['pending'::character varying, 'ready'::character varying, 'stale'::character varying, 'failed'::character varying, 'needs_review'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_localized_content_lookup`: `CREATE INDEX idx_localized_content_lookup ON public.localized_content USING btree (entity_type, entity_id, locale)`
- `uq_localized_content_entity_field_locale`: `CREATE UNIQUE INDEX uq_localized_content_entity_field_locale ON public.localized_content USING btree (entity_type, entity_id, field_name, locale)`

### `orders`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `order_code` | `VARCHAR(40)` | NO | — | — |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `plan_version_id` | `UUID` | NO | — | FK → `plan_versions.id` (ON DELETE RESTRICT) |
| `plan_code` | `VARCHAR(48)` | NO | — | — |
| `amount_vnd` | `INTEGER` | NO | — | — |
| `currency` | `VARCHAR(8)` | NO | `'VND'::character varying` | — |
| `gateway_code` | `VARCHAR(32)` | NO | — | — |
| `payment_reference` | `VARCHAR(64)` | NO | — | — |
| `status` | `VARCHAR(24)` | NO | `'pending'::character varying` | — |
| `expires_at` | `TIMESTAMPTZ` | YES | — | — |
| `paid_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `orders_order_code_key` (`order_code`), `orders_payment_reference_key` (`payment_reference`)

**Check Constraints:**
- `ck_orders_amount_non_negative`: `CHECK ((amount_vnd >= 0))`
- `ck_orders_status`: `CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'pending'::character varying, 'paid'::character varying, 'expired'::character varying, 'cancelled'::character varying, 'refunded'::character varying, 'disputed'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_orders_status_expires`: `CREATE INDEX idx_orders_status_expires ON public.orders USING btree (status, expires_at)`
- `idx_orders_user_created`: `CREATE INDEX idx_orders_user_created ON public.orders USING btree (user_id, created_at)`
- `orders_order_code_key`: `CREATE UNIQUE INDEX orders_order_code_key ON public.orders USING btree (order_code)`
- `orders_payment_reference_key`: `CREATE UNIQUE INDEX orders_payment_reference_key ON public.orders USING btree (payment_reference)`

### `payment_attempts`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `order_id` | `UUID` | NO | — | FK → `orders.id` (ON DELETE CASCADE) |
| `gateway_code` | `VARCHAR(32)` | NO | — | — |
| `idempotency_key` | `VARCHAR(128)` | NO | — | — |
| `amount_vnd` | `INTEGER` | NO | — | — |
| `status` | `VARCHAR(24)` | NO | `'pending'::character varying` | — |
| `provider_txn_id` | `VARCHAR(128)` | YES | — | — |
| `qr_payload` | `TEXT` | YES | — | — |
| `bank_snapshot` | `JSONB` | NO | `'{}'::jsonb` | — |
| `error_code` | `VARCHAR(64)` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `payment_attempts_idempotency_key_key` (`idempotency_key`)

**Check Constraints:**
- `ck_payment_attempts_status`: `CHECK (((status)::text = ANY ((ARRAY['initiated'::character varying, 'pending'::character varying, 'succeeded'::character varying, 'failed'::character varying, 'expired'::character varying, 'refunded'::character varying, 'disputed'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_payment_attempts_order`: `CREATE INDEX idx_payment_attempts_order ON public.payment_attempts USING btree (order_id, created_at)`
- `payment_attempts_idempotency_key_key`: `CREATE UNIQUE INDEX payment_attempts_idempotency_key_key ON public.payment_attempts USING btree (idempotency_key)`

### `payment_webhook_inbox`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `gateway_code` | `VARCHAR(32)` | NO | — | — |
| `event_id` | `VARCHAR(128)` | NO | — | — |
| `signature_valid` | `BOOLEAN` | NO | `false` | — |
| `payload_json` | `JSONB` | NO | `'{}'::jsonb` | — |
| `processing_status` | `VARCHAR(24)` | NO | `'received'::character varying` | — |
| `error_message` | `TEXT` | YES | — | — |
| `received_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `processed_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `payment_webhook_inbox_event_id_key` (`event_id`)

**Check Constraints:**
- `ck_payment_webhook_inbox_status`: `CHECK (((processing_status)::text = ANY ((ARRAY['received'::character varying, 'processed'::character varying, 'ignored'::character varying, 'failed'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_payment_webhook_inbox_gateway_received`: `CREATE INDEX idx_payment_webhook_inbox_gateway_received ON public.payment_webhook_inbox USING btree (gateway_code, received_at)`
- `payment_webhook_inbox_event_id_key`: `CREATE UNIQUE INDEX payment_webhook_inbox_event_id_key ON public.payment_webhook_inbox USING btree (event_id)`

### `payments`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `subscription_id` | `UUID` | NO | — | FK → `subscriptions.id` (ON DELETE CASCADE) |
| `gateway` | `VARCHAR(20)` | NO | — | — |
| `transaction_id` | `VARCHAR(128)` | YES | — | — |
| `idempotency_key` | `VARCHAR(128)` | NO | — | — |
| `amount` | `INTEGER` | NO | — | — |
| `currency` | `VARCHAR(3)` | NO | `'VND'::character varying` | — |
| `status` | `VARCHAR(24)` | NO | `'pending'::character varying` | — |
| `retry_count` | `SMALLINT` | NO | `0` | — |
| `raw_payload` | `JSONB` | NO | `'{}'::jsonb` | — |
| `paid_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `payments_idempotency_key_key` (`idempotency_key`), `payments_transaction_id_key` (`transaction_id`)

**Indexes (ngoài PK):**
- `idx_payments_transaction_id`: `CREATE INDEX idx_payments_transaction_id ON public.payments USING btree (transaction_id)`
- `idx_payments_user_created`: `CREATE INDEX idx_payments_user_created ON public.payments USING btree (user_id, created_at)`
- `payments_idempotency_key_key`: `CREATE UNIQUE INDEX payments_idempotency_key_key ON public.payments USING btree (idempotency_key)`
- `payments_transaction_id_key`: `CREATE UNIQUE INDEX payments_transaction_id_key ON public.payments USING btree (transaction_id)`

### `permissions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `code` | `VARCHAR(80)` | NO | — | — |
| `resource` | `VARCHAR(48)` | NO | — | — |
| `action` | `VARCHAR(32)` | NO | — | — |
| `scope` | `VARCHAR(24)` | NO | `'platform'::character varying` | — |
| `description` | `TEXT` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `permissions_code_key` (`code`)

**Check Constraints:**
- `ck_permissions_scope`: `CHECK (((scope)::text = ANY ((ARRAY['platform'::character varying, 'organization'::character varying, 'resource'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `permissions_code_key`: `CREATE UNIQUE INDEX permissions_code_key ON public.permissions USING btree (code)`

### `plan_entitlements`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `plan_version_id` | `UUID` | NO | — | FK → `plan_versions.id` (ON DELETE CASCADE) |
| `feature_key` | `VARCHAR(64)` | NO | — | — |
| `is_enabled` | `BOOLEAN` | NO | `false` | — |
| `quota_limit` | `INTEGER` | YES | — | — |
| `quota_period` | `VARCHAR(24)` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `uq_plan_entitlements_ver_feat` (`plan_version_id, feature_key`)

**Indexes (ngoài PK):**
- `idx_plan_entitlements_version`: `CREATE INDEX idx_plan_entitlements_version ON public.plan_entitlements USING btree (plan_version_id)`
- `uq_plan_entitlements_ver_feat`: `CREATE UNIQUE INDEX uq_plan_entitlements_ver_feat ON public.plan_entitlements USING btree (plan_version_id, feature_key)`

### `plan_versions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `plan_code` | `VARCHAR(48)` | NO | — | — |
| `version_number` | `INTEGER` | NO | `1` | — |
| `status` | `VARCHAR(24)` | NO | `'draft'::character varying` | — |
| `name_vi` | `VARCHAR(120)` | NO | — | — |
| `name_en` | `VARCHAR(120)` | NO | — | — |
| `description_vi` | `TEXT` | YES | — | — |
| `description_en` | `TEXT` | YES | — | — |
| `billing_type` | `VARCHAR(24)` | NO | `'one_time'::character varying` | — |
| `price_vnd` | `INTEGER` | NO | `0` | — |
| `currency` | `VARCHAR(3)` | NO | `'VND'::character varying` | — |
| `duration_days` | `INTEGER` | YES | — | — |
| `ai_quota_limit` | `INTEGER` | YES | — | — |
| `is_featured` | `BOOLEAN` | NO | `false` | — |
| `effective_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `submitted_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `approved_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `approved_at` | `TIMESTAMPTZ` | YES | — | — |
| `published_at` | `TIMESTAMPTZ` | YES | — | — |
| `archived_at` | `TIMESTAMPTZ` | YES | — | — |
| `change_reason` | `TEXT` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `uq_plan_versions_code_ver` (`plan_code, version_number`)

**Check Constraints:**
- `ck_plan_versions_billing_type`: `CHECK (((billing_type)::text = ANY ((ARRAY['free'::character varying, 'one_time'::character varying, 'recurring'::character varying])::text[])))`
- `ck_plan_versions_duration_positive`: `CHECK (((duration_days IS NULL) OR (duration_days > 0)))`
- `ck_plan_versions_price_non_negative`: `CHECK ((price_vnd >= 0))`
- `ck_plan_versions_status`: `CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'pending_approval'::character varying, 'published'::character varying, 'archived'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_plan_versions_code_status`: `CREATE INDEX idx_plan_versions_code_status ON public.plan_versions USING btree (plan_code, status)`
- `uq_plan_versions_code_ver`: `CREATE UNIQUE INDEX uq_plan_versions_code_ver ON public.plan_versions USING btree (plan_code, version_number)`

### `portfolios`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `resume_id` | `UUID` | YES | — | FK → `resumes.id` (ON DELETE SET NULL) |
| `template` | `VARCHAR(32)` | NO | — | — |
| `slug` | `VARCHAR(120)` | NO | — | — |
| `portfolio_url` | `VARCHAR(500)` | NO | — | — |
| `pdf_url` | `VARCHAR(500)` | YES | — | — |
| `qr_url` | `VARCHAR(500)` | YES | — | — |
| `content` | `JSONB` | NO | — | — |
| `is_published` | `BOOLEAN` | NO | `true` | — |
| `model_used` | `VARCHAR(64)` | NO | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `deleted_at` | `TIMESTAMPTZ` | YES | — | — |
| `language` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `custom_domain` | `VARCHAR(255)` | YES | — | — |
| `view_count` | `INTEGER` | NO | `0` | — |
| `qr_scan_count` | `INTEGER` | NO | `0` | — |
| `last_viewed_at` | `TIMESTAMPTZ` | YES | — | — |

**Unique Constraints:** `portfolios_slug_key` (`slug`)

**Check Constraints:**
- `ck_portfolios_language`: `CHECK (((language)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_portfolios_slug`: `CREATE UNIQUE INDEX idx_portfolios_slug ON public.portfolios USING btree (slug)`
- `idx_portfolios_user_id`: `CREATE INDEX idx_portfolios_user_id ON public.portfolios USING btree (user_id)`
- `portfolios_slug_key`: `CREATE UNIQUE INDEX portfolios_slug_key ON public.portfolios USING btree (slug)`
- `uq_portfolios_custom_domain`: `CREATE UNIQUE INDEX uq_portfolios_custom_domain ON public.portfolios USING btree (custom_domain) WHERE ((custom_domain IS NOT NULL) AND (deleted_at IS NULL))`
- `uq_portfolios_user_language`: `CREATE UNIQUE INDEX uq_portfolios_user_language ON public.portfolios USING btree (user_id, language) WHERE (deleted_at IS NULL)`

### `quota_reservations`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `idempotency_key` | `VARCHAR(128)` | NO | — | — |
| `feature` | `VARCHAR(48)` | NO | — | — |
| `billing_month` | `VARCHAR(7)` | NO | — | — |
| `units` | `SMALLINT` | NO | `1` | — |
| `status` | `VARCHAR(24)` | NO | `'reserved'::character varying` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `uq_quota_reservations_user_key` (`user_id, idempotency_key`)

**Check Constraints:**
- `ck_quota_reservations_status`: `CHECK (((status)::text = ANY ((ARRAY['reserved'::character varying, 'committed'::character varying, 'released'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_quota_reservations_user_month`: `CREATE INDEX idx_quota_reservations_user_month ON public.quota_reservations USING btree (user_id, billing_month, status)`
- `uq_quota_reservations_user_key`: `CREATE UNIQUE INDEX uq_quota_reservations_user_key ON public.quota_reservations USING btree (user_id, idempotency_key)`

### `reconciliation_items`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `order_id` | `UUID` | NO | — | FK → `orders.id` (ON DELETE CASCADE) |
| `payment_attempt_id` | `UUID` | YES | — | FK → `payment_attempts.id` (ON DELETE SET NULL) |
| `gateway_code` | `VARCHAR(32)` | NO | — | — |
| `bank_txn_id` | `VARCHAR(128)` | YES | — | — |
| `expected_amount_vnd` | `INTEGER` | NO | — | — |
| `received_amount_vnd` | `INTEGER` | YES | — | — |
| `expected_reference` | `VARCHAR(64)` | NO | — | — |
| `received_reference` | `VARCHAR(128)` | YES | — | — |
| `beneficiary_matched` | `BOOLEAN` | NO | `false` | — |
| `mismatch_reason` | `TEXT` | YES | — | — |
| `status` | `VARCHAR(24)` | NO | `'pending'::character varying` | — |
| `submitted_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `resolved_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `resolution_note` | `TEXT` | YES | — | — |
| `resolved_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `reconciliation_items_bank_txn_id_key` (`bank_txn_id`)

**Check Constraints:**
- `ck_reconciliation_items_status`: `CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'matched'::character varying, 'mismatch'::character varying, 'approved'::character varying, 'rejected'::character varying, 'refunded'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_reconciliation_items_order`: `CREATE INDEX idx_reconciliation_items_order ON public.reconciliation_items USING btree (order_id)`
- `idx_reconciliation_items_status_created`: `CREATE INDEX idx_reconciliation_items_status_created ON public.reconciliation_items USING btree (status, created_at)`
- `reconciliation_items_bank_txn_id_key`: `CREATE UNIQUE INDEX reconciliation_items_bank_txn_id_key ON public.reconciliation_items USING btree (bank_txn_id)`

### `referral_accounts`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `referral_code` | `VARCHAR(32)` | NO | — | — |
| `total_referrals` | `INTEGER` | NO | `0` | — |
| `total_premium_days_earned` | `INTEGER` | NO | `0` | — |
| `total_bonus_credits_earned` | `INTEGER` | NO | `0` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `referral_accounts_referral_code_key` (`referral_code`), `referral_accounts_user_id_key` (`user_id`)

**Indexes (ngoài PK):**
- `idx_referral_accounts_code`: `CREATE UNIQUE INDEX idx_referral_accounts_code ON public.referral_accounts USING btree (referral_code)`
- `referral_accounts_referral_code_key`: `CREATE UNIQUE INDEX referral_accounts_referral_code_key ON public.referral_accounts USING btree (referral_code)`
- `referral_accounts_user_id_key`: `CREATE UNIQUE INDEX referral_accounts_user_id_key ON public.referral_accounts USING btree (user_id)`

### `referrals`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `referrer_user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `referee_user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `referral_code` | `VARCHAR(32)` | NO | — | — |
| `status` | `VARCHAR(24)` | NO | `'rewarded'::character varying` | — |
| `referrer_premium_days` | `INTEGER` | NO | `7` | — |
| `referrer_bonus_credits` | `INTEGER` | NO | `5` | — |
| `referee_bonus_credits` | `INTEGER` | NO | `3` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `referrals_referee_user_id_key` (`referee_user_id`)

**Indexes (ngoài PK):**
- `idx_referrals_referrer`: `CREATE INDEX idx_referrals_referrer ON public.referrals USING btree (referrer_user_id, created_at)`
- `referrals_referee_user_id_key`: `CREATE UNIQUE INDEX referrals_referee_user_id_key ON public.referrals USING btree (referee_user_id)`

### `resume_analysis`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `resume_id` | `UUID` | NO | — | FK → `resumes.id` (ON DELETE CASCADE) |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `target_role` | `VARCHAR(120)` | YES | — | — |
| `ats_score` | `SMALLINT` | NO | — | — |
| `score_breakdown` | `JSONB` | NO | — | — |
| `summary` | `TEXT` | NO | — | — |
| `extracted_skills` | `JSONB` | NO | `'[]'::jsonb` | — |
| `strengths` | `JSONB` | NO | `'[]'::jsonb` | — |
| `weaknesses` | `JSONB` | NO | `'[]'::jsonb` | — |
| `recommendations` | `JSONB` | NO | `'[]'::jsonb` | — |
| `model_used` | `VARCHAR(64)` | NO | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Check Constraints:**
- `ck_resume_analysis_ats_score`: `CHECK (((ats_score >= 0) AND (ats_score <= 100)))`

**Indexes (ngoài PK):**
- `idx_resume_analysis_resume_id`: `CREATE INDEX idx_resume_analysis_resume_id ON public.resume_analysis USING btree (resume_id)`
- `idx_resume_analysis_user_created`: `CREATE INDEX idx_resume_analysis_user_created ON public.resume_analysis USING btree (user_id, created_at)`

### `resume_jd_matches`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `resume_id` | `UUID` | NO | — | FK → `resumes.id` (ON DELETE CASCADE) |
| `job_title` | `VARCHAR(160)` | YES | — | — |
| `job_description` | `TEXT` | NO | — | — |
| `language` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `match_score` | `SMALLINT` | NO | — | — |
| `summary` | `TEXT` | NO | — | — |
| `matched_keywords` | `JSONB` | NO | `'[]'::jsonb` | — |
| `missing_keywords` | `JSONB` | NO | `'[]'::jsonb` | — |
| `model_used` | `VARCHAR(64)` | NO | — | — |
| `latency_ms` | `INTEGER` | NO | `0` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `deleted_at` | `TIMESTAMPTZ` | YES | — | — |

**Check Constraints:**
- `ck_resume_jd_matches_score`: `CHECK (((match_score >= 0) AND (match_score <= 100)))`

**Indexes (ngoài PK):**
- `idx_resume_jd_matches_resume_created`: `CREATE INDEX idx_resume_jd_matches_resume_created ON public.resume_jd_matches USING btree (resume_id, created_at)`
- `idx_resume_jd_matches_user_created`: `CREATE INDEX idx_resume_jd_matches_user_created ON public.resume_jd_matches USING btree (user_id, created_at)`

### `resume_jd_suggestions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `match_id` | `UUID` | NO | — | FK → `resume_jd_matches.id` (ON DELETE CASCADE) |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `sort_order` | `SMALLINT` | NO | `0` | — |
| `section` | `VARCHAR(80)` | NO | — | — |
| `current_excerpt` | `TEXT` | NO | — | — |
| `suggested_rewrite` | `TEXT` | NO | — | — |
| `reason` | `TEXT` | NO | — | — |
| `target_profile_section` | `VARCHAR(24)` | YES | — | — |
| `target_item_id` | `UUID` | YES | — | — |
| `target_label` | `VARCHAR(320)` | YES | — | — |
| `sync_status` | `VARCHAR(16)` | NO | `'unsynced'::character varying` | — |
| `sync_mode` | `VARCHAR(16)` | YES | — | — |
| `synced_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `deleted_at` | `TIMESTAMPTZ` | YES | — | — |

**Check Constraints:**
- `ck_resume_jd_suggestions_sync_status`: `CHECK (((sync_status)::text = ANY ((ARRAY['unsynced'::character varying, 'synced'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_resume_jd_suggestions_match`: `CREATE INDEX idx_resume_jd_suggestions_match ON public.resume_jd_suggestions USING btree (match_id, sort_order)`

### `resumes`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `file_name` | `VARCHAR(255)` | NO | — | — |
| `file_url` | `VARCHAR(500)` | NO | — | — |
| `r2_object_key` | `VARCHAR(500)` | NO | — | — |
| `mime_type` | `VARCHAR(120)` | NO | — | — |
| `file_size_bytes` | `INTEGER` | NO | — | — |
| `parsed_text` | `TEXT` | YES | — | — |
| `parsed_sections` | `JSONB` | NO | `'{}'::jsonb` | — |
| `parse_status` | `VARCHAR(24)` | NO | `'pending'::character varying` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `deleted_at` | `TIMESTAMPTZ` | YES | — | — |

**Indexes (ngoài PK):**
- `idx_resumes_user_created`: `CREATE INDEX idx_resumes_user_created ON public.resumes USING btree (user_id, created_at)`

### `role_assignments`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `subject_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `role_id` | `UUID` | NO | — | FK → `roles.id` (ON DELETE CASCADE) |
| `scope_type` | `VARCHAR(24)` | NO | `'platform'::character varying` | — |
| `scope_id` | `UUID` | YES | — | — |
| `granted_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `is_active` | `BOOLEAN` | NO | `true` | — |
| `revoked_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Check Constraints:**
- `ck_role_assignments_scope_type`: `CHECK (((scope_type)::text = ANY ((ARRAY['platform'::character varying, 'organization'::character varying, 'resource'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_role_assignments_subject_active`: `CREATE INDEX idx_role_assignments_subject_active ON public.role_assignments USING btree (subject_id, is_active)`

### `role_permissions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `role_id` | `UUID` | NO | — | FK → `roles.id` (ON DELETE CASCADE) |
| `permission_id` | `UUID` | NO | — | FK → `permissions.id` (ON DELETE CASCADE) |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `uq_role_permissions_pair` (`role_id, permission_id`)

**Indexes (ngoài PK):**
- `idx_role_permissions_role_id`: `CREATE INDEX idx_role_permissions_role_id ON public.role_permissions USING btree (role_id)`
- `uq_role_permissions_pair`: `CREATE UNIQUE INDEX uq_role_permissions_pair ON public.role_permissions USING btree (role_id, permission_id)`

### `roles`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `code` | `VARCHAR(48)` | NO | — | — |
| `name_vi` | `VARCHAR(120)` | NO | — | — |
| `name_en` | `VARCHAR(120)` | NO | — | — |
| `description` | `TEXT` | YES | — | — |
| `is_system` | `BOOLEAN` | NO | `true` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `roles_code_key` (`code`)

**Indexes (ngoài PK):**
- `roles_code_key`: `CREATE UNIQUE INDEX roles_code_key ON public.roles USING btree (code)`

### `salary_reports`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `role_title` | `VARCHAR(160)` | NO | — | — |
| `seniority_level` | `VARCHAR(32)` | NO | — | — |
| `location` | `VARCHAR(120)` | NO | — | — |
| `language` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `currency` | `VARCHAR(8)` | NO | `'VND'::character varying` | — |
| `min_monthly` | `INTEGER` | NO | — | — |
| `median_monthly` | `INTEGER` | NO | — | — |
| `p75_monthly` | `INTEGER` | NO | — | — |
| `max_monthly` | `INTEGER` | NO | — | — |
| `market_summary` | `TEXT` | NO | — | — |
| `promotion_forecast` | `JSONB` | NO | — | — |
| `compensation_trends` | `JSONB` | NO | — | — |
| `negotiation_tips` | `JSONB` | NO | — | — |
| `model_used` | `VARCHAR(64)` | NO | `'gemini'::character varying` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_salary_reports_user_created`: `CREATE INDEX idx_salary_reports_user_created ON public.salary_reports USING btree (user_id, created_at)`

### `skill_gaps`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `roadmap_id` | `UUID` | YES | — | FK → `career_roadmaps.id` (ON DELETE SET NULL) |
| `current_role` | `VARCHAR(120)` | NO | — | — |
| `target_role` | `VARCHAR(120)` | NO | — | — |
| `readiness_score` | `SMALLINT` | NO | — | — |
| `matched_skills` | `JSONB` | NO | `'[]'::jsonb` | — |
| `missing_skills` | `JSONB` | NO | `'[]'::jsonb` | — |
| `certification_suggestions` | `JSONB` | NO | `'[]'::jsonb` | — |
| `model_used` | `VARCHAR(64)` | NO | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Check Constraints:**
- `ck_skill_gaps_readiness_score`: `CHECK (((readiness_score >= 0) AND (readiness_score <= 100)))`

**Indexes (ngoài PK):**
- `idx_skill_gaps_user_created`: `CREATE INDEX idx_skill_gaps_user_created ON public.skill_gaps USING btree (user_id, created_at)`

### `skill_roi_items`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `report_id` | `UUID` | NO | — | FK → `salary_reports.id` (ON DELETE CASCADE) |
| `skill_name` | `VARCHAR(120)` | NO | — | — |
| `estimated_uplift_pct` | `SMALLINT` | NO | — | — |
| `estimated_uplift_monthly` | `INTEGER` | NO | — | — |
| `learning_months` | `SMALLINT` | NO | — | — |
| `demand_score` | `SMALLINT` | NO | — | — |
| `rationale` | `TEXT` | NO | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Indexes (ngoài PK):**
- `idx_skill_roi_report`: `CREATE INDEX idx_skill_roi_report ON public.skill_roi_items USING btree (report_id)`

### `skills`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `name` | `VARCHAR(100)` | NO | — | — |
| `normalized_name` | `VARCHAR(100)` | NO | — | — |
| `category` | `VARCHAR(64)` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `skills_name_key` (`name`), `skills_normalized_name_key` (`normalized_name`)

**Indexes (ngoài PK):**
- `idx_skills_normalized_name`: `CREATE INDEX idx_skills_normalized_name ON public.skills USING btree (normalized_name)`
- `skills_name_key`: `CREATE UNIQUE INDEX skills_name_key ON public.skills USING btree (name)`
- `skills_normalized_name_key`: `CREATE UNIQUE INDEX skills_normalized_name_key ON public.skills USING btree (normalized_name)`

### `subscriptions`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `plan` | `VARCHAR(20)` | NO | `'free'::character varying` | — |
| `status` | `VARCHAR(20)` | NO | `'active'::character varying` | — |
| `ai_quota_limit` | `INTEGER` | YES | `5` | — |
| `started_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `expires_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `billing_tier` | `VARCHAR(32)` | NO | `'free'::character varying` | — |
| `bonus_ai_credits` | `INTEGER` | NO | `0` | — |

**Unique Constraints:** `subscriptions_user_id_key` (`user_id`)

**Check Constraints:**
- `ck_subscriptions_billing_tier`: `CHECK (((billing_tier)::text = ANY ((ARRAY['free'::character varying, 'job_hunt_pass'::character varying, 'monthly_premium'::character varying, 'professional'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_subscriptions_status_expires`: `CREATE INDEX idx_subscriptions_status_expires ON public.subscriptions USING btree (status, expires_at)`
- `subscriptions_user_id_key`: `CREATE UNIQUE INDEX subscriptions_user_id_key ON public.subscriptions USING btree (user_id)`

### `taxonomy_aliases`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `old_code` | `VARCHAR(64)` | NO | — | — |
| `canonical_code` | `VARCHAR(64)` | NO | — | FK → `taxonomy_nodes.code` (ON DELETE CASCADE) |
| `alias_vi` | `VARCHAR(200)` | YES | — | — |
| `alias_en` | `VARCHAR(200)` | YES | — | — |
| `reason` | `TEXT` | YES | — | — |
| `effective_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `created_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `taxonomy_aliases_old_code_key` (`old_code`)

**Indexes (ngoài PK):**
- `idx_taxonomy_aliases_canonical`: `CREATE INDEX idx_taxonomy_aliases_canonical ON public.taxonomy_aliases USING btree (canonical_code)`
- `taxonomy_aliases_old_code_key`: `CREATE UNIQUE INDEX taxonomy_aliases_old_code_key ON public.taxonomy_aliases USING btree (old_code)`

### `taxonomy_nodes`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `code` | `VARCHAR(64)` | NO | — | — |
| `level` | `SMALLINT` | NO | — | — |
| `parent_code` | `VARCHAR(64)` | YES | — | FK → `taxonomy_nodes.code` (ON DELETE RESTRICT) |
| `name_vi` | `VARCHAR(200)` | NO | — | — |
| `name_en` | `VARCHAR(200)` | NO | — | — |
| `description_vi` | `TEXT` | YES | — | — |
| `description_en` | `TEXT` | YES | — | — |
| `legacy_user_class` | `VARCHAR(32)` | NO | `'engineer'::character varying` | — |
| `sort_order` | `INTEGER` | NO | `0` | — |
| `is_active` | `BOOLEAN` | NO | `true` | — |
| `version` | `INTEGER` | NO | `1` | — |
| `effective_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `deleted_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `taxonomy_nodes_code_key` (`code`)

**Check Constraints:**
- `ck_taxonomy_nodes_level`: `CHECK ((level = ANY (ARRAY[1, 2, 3])))`
- `ck_taxonomy_nodes_parent_level`: `CHECK ((((level = 1) AND (parent_code IS NULL)) OR ((level = ANY (ARRAY[2, 3])) AND (parent_code IS NOT NULL))))`

**Indexes (ngoài PK):**
- `idx_taxonomy_nodes_active`: `CREATE INDEX idx_taxonomy_nodes_active ON public.taxonomy_nodes USING btree (is_active, deleted_at)`
- `idx_taxonomy_nodes_level_parent`: `CREATE INDEX idx_taxonomy_nodes_level_parent ON public.taxonomy_nodes USING btree (level, parent_code, sort_order)`
- `taxonomy_nodes_code_key`: `CREATE UNIQUE INDEX taxonomy_nodes_code_key ON public.taxonomy_nodes USING btree (code)`

### `translation_jobs`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `entity_type` | `VARCHAR(48)` | NO | — | — |
| `entity_id` | `UUID` | NO | — | — |
| `field_name` | `VARCHAR(64)` | NO | — | — |
| `source_locale` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `target_locale` | `VARCHAR(8)` | NO | `'en'::character varying` | — |
| `source_version` | `INTEGER` | NO | `1` | — |
| `status` | `VARCHAR(24)` | NO | `'pending'::character varying` | — |
| `attempts` | `INTEGER` | NO | `0` | — |
| `max_attempts` | `INTEGER` | NO | `3` | — |
| `error_code` | `VARCHAR(64)` | YES | — | — |
| `error_message` | `TEXT` | YES | — | — |
| `is_sensitive` | `BOOLEAN` | NO | `false` | — |
| `requested_by` | `UUID` | YES | — | FK → `users.id` (ON DELETE SET NULL) |
| `completed_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Check Constraints:**
- `ck_translation_jobs_src_locale`: `CHECK (((source_locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))`
- `ck_translation_jobs_status`: `CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'ready'::character varying, 'stale'::character varying, 'failed'::character varying, 'needs_review'::character varying])::text[])))`
- `ck_translation_jobs_tgt_locale`: `CHECK (((target_locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_translation_jobs_entity`: `CREATE INDEX idx_translation_jobs_entity ON public.translation_jobs USING btree (entity_type, entity_id, field_name)`
- `idx_translation_jobs_status_created`: `CREATE INDEX idx_translation_jobs_status_created ON public.translation_jobs USING btree (status, created_at)`

### `user_profiles`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `title` | `VARCHAR(200)` | YES | — | — |
| `current_role` | `VARCHAR(120)` | YES | — | — |
| `target_role` | `VARCHAR(120)` | YES | — | — |
| `location` | `VARCHAR(120)` | YES | — | — |
| `bio` | `TEXT` | YES | — | — |
| `linkedin_url` | `VARCHAR(500)` | YES | — | — |
| `github_url` | `VARCHAR(500)` | YES | — | — |
| `completeness_score` | `SMALLINT` | NO | `0` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `avatar_url` | `VARCHAR(500)` | YES | — | — |
| `avatar_object_key` | `VARCHAR(500)` | YES | — | — |
| `industry_group_code` | `VARCHAR(64)` | YES | — | — |
| `industry_sector_code` | `VARCHAR(64)` | YES | — | — |
| `specialization_code` | `VARCHAR(64)` | YES | — | — |
| `preferred_locale` | `VARCHAR(8)` | NO | `'vi'::character varying` | — |
| `bilingual_auto_translate_consent` | `BOOLEAN` | NO | `false` | — |

**Unique Constraints:** `user_profiles_user_id_key` (`user_id`)

**Check Constraints:**
- `ck_user_profiles_preferred_locale`: `CHECK (((preferred_locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))`

**Indexes (ngoài PK):**
- `idx_user_profiles_taxonomy`: `CREATE INDEX idx_user_profiles_taxonomy ON public.user_profiles USING btree (industry_group_code, industry_sector_code, specialization_code) WHERE (specialization_code IS NOT NULL)`
- `user_profiles_user_id_key`: `CREATE UNIQUE INDEX user_profiles_user_id_key ON public.user_profiles USING btree (user_id)`

### `user_skills`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `user_id` | `UUID` | NO | — | FK → `users.id` (ON DELETE CASCADE) |
| `skill_id` | `UUID` | NO | — | FK → `skills.id` (ON DELETE CASCADE) |
| `proficiency` | `VARCHAR(20)` | NO | — | — |
| `years_of_experience` | `NUMERIC(4,1)` | NO | `0.0` | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |

**Unique Constraints:** `uq_user_skills_user_skill` (`user_id, skill_id`)

**Indexes (ngoài PK):**
- `idx_user_skills_user_id`: `CREATE INDEX idx_user_skills_user_id ON public.user_skills USING btree (user_id)`
- `uq_user_skills_user_skill`: `CREATE UNIQUE INDEX uq_user_skills_user_skill ON public.user_skills USING btree (user_id, skill_id)`

### `users`

| Cột | Kiểu dữ liệu | Nullable | Default | Ghi chú |
|---|---|---|---|---|
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `supabase_uid` | `UUID` | YES | — | — |
| `email` | `VARCHAR(255)` | NO | — | — |
| `password_hash` | `VARCHAR(255)` | YES | — | — |
| `full_name` | `VARCHAR(150)` | NO | — | — |
| `user_class` | `VARCHAR(32)` | NO | — | — |
| `email_verified` | `BOOLEAN` | NO | `false` | — |
| `is_active` | `BOOLEAN` | NO | `true` | — |
| `last_login_at` | `TIMESTAMPTZ` | YES | — | — |
| `created_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `updated_at` | `TIMESTAMPTZ` | NO | `now()` | — |
| `deleted_at` | `TIMESTAMPTZ` | YES | — | — |

**Unique Constraints:** `users_email_key` (`email`), `users_supabase_uid_key` (`supabase_uid`)

**Indexes (ngoài PK):**
- `idx_users_email`: `CREATE INDEX idx_users_email ON public.users USING btree (email)`
- `idx_users_supabase_uid`: `CREATE INDEX idx_users_supabase_uid ON public.users USING btree (supabase_uid)`
- `users_email_key`: `CREATE UNIQUE INDEX users_email_key ON public.users USING btree (email)`
- `users_supabase_uid_key`: `CREATE UNIQUE INDEX users_supabase_uid_key ON public.users USING btree (supabase_uid)`
