-- CareerOS AI — Live PostgreSQL Schema DDL Snapshot (Read-Only Export)
-- Exported at: 2026-12-16 01:01 UTC
-- PostgreSQL: PostgreSQL 17.12 on aarch64-unknown-linux-gnu, compiled by gcc (GCC) 15.2.0, 64-bit
-- Alembic Revision: 018_taxonomy_master_data
-- Total tables in public: 52

-- Table: public.admin_audit_events
CREATE TABLE IF NOT EXISTS public.admin_audit_events (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    actor_id UUID,
    actor_email VARCHAR(255),
    actor_roles JSONB NOT NULL DEFAULT '[]'::jsonb,
    action VARCHAR(80) NOT NULL,
    resource_type VARCHAR(48) NOT NULL,
    resource_id VARCHAR(120),
    scope_type VARCHAR(24) NOT NULL DEFAULT 'platform'::character varying,
    scope_id UUID,
    before_redacted JSONB,
    after_redacted JSONB,
    reason TEXT,
    ip_address VARCHAR(64),
    user_agent VARCHAR(300),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT admin_audit_events_actor_id_fkey FOREIGN KEY (actor_id) REFERENCES public.users(id) ON DELETE SET NULL
);
CREATE INDEX idx_admin_audit_action_created ON public.admin_audit_events USING btree (action, created_at);
CREATE INDEX idx_admin_audit_actor_created ON public.admin_audit_events USING btree (actor_id, created_at);

-- Table: public.ai_usage_logs
CREATE TABLE IF NOT EXISTS public.ai_usage_logs (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    feature VARCHAR(48) NOT NULL,
    provider VARCHAR(32) NOT NULL,
    model VARCHAR(64) NOT NULL,
    fallback_used BOOLEAN NOT NULL DEFAULT false,
    tokens INTEGER NOT NULL DEFAULT 0,
    prompt_tokens INTEGER NOT NULL DEFAULT 0,
    completion_tokens INTEGER NOT NULL DEFAULT 0,
    cost NUMERIC(10,6) NOT NULL DEFAULT 0,
    latency_ms INTEGER NOT NULL,
    status VARCHAR(24) NOT NULL,
    billing_month VARCHAR(7) NOT NULL,
    error_code VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    billable BOOLEAN NOT NULL DEFAULT true,
    PRIMARY KEY (id),
    CONSTRAINT ai_usage_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_ai_usage_created ON public.ai_usage_logs USING btree (created_at);
CREATE INDEX idx_ai_usage_user_month_billable ON public.ai_usage_logs USING btree (user_id, billing_month, status, billable);
CREATE INDEX idx_ai_usage_user_month_status ON public.ai_usage_logs USING btree (user_id, billing_month, status);

-- Table: public.alembic_version
CREATE TABLE IF NOT EXISTS public.alembic_version (
    version_num VARCHAR(32) NOT NULL,
    PRIMARY KEY (version_num)
);
CREATE UNIQUE INDEX alembic_version_pkc ON public.alembic_version USING btree (version_num);

-- Table: public.analytics_events
CREATE TABLE IF NOT EXISTS public.analytics_events (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    event_name VARCHAR(64) NOT NULL,
    session_id VARCHAR(64),
    context VARCHAR(64) NOT NULL DEFAULT 'platform'::character varying,
    event_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    event_month VARCHAR(7) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT analytics_events_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_analytics_events_name_created ON public.analytics_events USING btree (event_name, created_at);
CREATE INDEX idx_analytics_events_user_month ON public.analytics_events USING btree (user_id, event_month);

-- Table: public.approval_requests
CREATE TABLE IF NOT EXISTS public.approval_requests (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    request_type VARCHAR(48) NOT NULL,
    resource_type VARCHAR(48) NOT NULL,
    resource_id VARCHAR(120) NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(24) NOT NULL DEFAULT 'pending'::character varying,
    requested_by UUID,
    reviewed_by UUID,
    review_note TEXT,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT approval_requests_requested_by_fkey FOREIGN KEY (requested_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT approval_requests_reviewed_by_fkey FOREIGN KEY (reviewed_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT ck_approval_requests_status CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'approved'::character varying, 'rejected'::character varying, 'cancelled'::character varying])::text[])))
);
CREATE INDEX idx_approval_requests_status_created ON public.approval_requests USING btree (status, created_at);

-- Table: public.audit_logs
CREATE TABLE IF NOT EXISTS public.audit_logs (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID,
    action VARCHAR(80) NOT NULL,
    resource_type VARCHAR(48) NOT NULL,
    resource_id UUID,
    ip_address INET,
    user_agent VARCHAR(300),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT audit_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE SET NULL
);
CREATE INDEX idx_audit_logs_action_created ON public.audit_logs USING btree (action, created_at);
CREATE INDEX idx_audit_logs_user_created ON public.audit_logs USING btree (user_id, created_at);

-- Table: public.career_goals
CREATE TABLE IF NOT EXISTS public.career_goals (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    title VARCHAR(200) NOT NULL,
    category VARCHAR(32) NOT NULL,
    target_metric VARCHAR(120),
    target_date DATE,
    progress_pct SMALLINT NOT NULL DEFAULT 0,
    status VARCHAR(24) NOT NULL DEFAULT 'active'::character varying,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT career_goals_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_career_goals_user_status ON public.career_goals USING btree (user_id, status);

-- Table: public.career_health_scores
CREATE TABLE IF NOT EXISTS public.career_health_scores (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    health_score SMALLINT NOT NULL,
    success_score SMALLINT NOT NULL,
    health_breakdown JSONB NOT NULL,
    success_breakdown JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT career_health_scores_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_career_health_user_created ON public.career_health_scores USING btree (user_id, created_at);

-- Table: public.career_roadmaps
CREATE TABLE IF NOT EXISTS public.career_roadmaps (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    resume_id UUID,
    current_role VARCHAR(120) NOT NULL,
    target_role VARCHAR(120) NOT NULL,
    duration_months SMALLINT NOT NULL DEFAULT 12,
    roadmap JSONB NOT NULL,
    certification_suggestions JSONB NOT NULL DEFAULT '[]'::jsonb,
    model_used VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT career_roadmaps_resume_id_fkey FOREIGN KEY (resume_id) REFERENCES public.resumes(id) ON DELETE SET NULL,
    CONSTRAINT career_roadmaps_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_career_roadmaps_user_created ON public.career_roadmaps USING btree (user_id, created_at);

-- Table: public.certifications
CREATE TABLE IF NOT EXISTS public.certifications (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    name VARCHAR(200) NOT NULL,
    issuer VARCHAR(150) NOT NULL,
    issue_date DATE,
    expiry_date DATE,
    credential_url VARCHAR(500),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT certifications_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_certifications_user_id ON public.certifications USING btree (user_id);

-- Table: public.config_versions
CREATE TABLE IF NOT EXISTS public.config_versions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    config_key VARCHAR(100) NOT NULL,
    category VARCHAR(32) NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    value_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    is_active BOOLEAN NOT NULL DEFAULT true,
    change_reason TEXT,
    created_by UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT uq_config_versions_key_ver UNIQUE (config_key, version),
    CONSTRAINT config_versions_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT ck_config_versions_category CHECK (((category)::text = ANY ((ARRAY['ai_quotas'::character varying, 'model_routing'::character varying, 'payment'::character varying, 'notification'::character varying, 'master_data'::character varying])::text[])))
);
CREATE INDEX idx_config_versions_key_active ON public.config_versions USING btree (config_key, is_active);
CREATE UNIQUE INDEX uq_config_versions_key_ver ON public.config_versions USING btree (config_key, version);

-- Table: public.cover_letters
CREATE TABLE IF NOT EXISTS public.cover_letters (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    resume_id UUID,
    company_name VARCHAR(160) NOT NULL,
    job_title VARCHAR(160) NOT NULL,
    tone VARCHAR(32) NOT NULL DEFAULT 'professional'::character varying,
    language VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    subject_line VARCHAR(220) NOT NULL,
    content_markdown TEXT NOT NULL,
    key_highlights JSONB NOT NULL,
    model_used VARCHAR(64) NOT NULL DEFAULT 'claude'::character varying,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT cover_letters_resume_id_fkey FOREIGN KEY (resume_id) REFERENCES public.resumes(id) ON DELETE SET NULL,
    CONSTRAINT cover_letters_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_cover_letters_user_created ON public.cover_letters USING btree (user_id, created_at);

-- Table: public.educations
CREATE TABLE IF NOT EXISTS public.educations (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    institution VARCHAR(200) NOT NULL,
    degree VARCHAR(120) NOT NULL,
    field_of_study VARCHAR(150),
    start_year SMALLINT,
    end_year SMALLINT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT educations_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_educations_user_id ON public.educations USING btree (user_id);

-- Table: public.experiences
CREATE TABLE IF NOT EXISTS public.experiences (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    company VARCHAR(150) NOT NULL,
    position VARCHAR(150) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    is_current BOOLEAN NOT NULL DEFAULT false,
    description TEXT,
    sort_order SMALLINT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT experiences_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_experiences_user_id ON public.experiences USING btree (user_id, start_date);

-- Table: public.feature_flags
CREATE TABLE IF NOT EXISTS public.feature_flags (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    key VARCHAR(100) NOT NULL,
    name_vi VARCHAR(160) NOT NULL,
    name_en VARCHAR(160) NOT NULL,
    description TEXT,
    is_enabled BOOLEAN NOT NULL DEFAULT false,
    scope_type VARCHAR(24) NOT NULL DEFAULT 'platform'::character varying,
    version INTEGER NOT NULL DEFAULT 1,
    previous_state JSONB,
    updated_by UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT feature_flags_key_key UNIQUE (key),
    CONSTRAINT feature_flags_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT ck_feature_flags_scope_type CHECK (((scope_type)::text = ANY ((ARRAY['platform'::character varying, 'organization'::character varying, 'resource'::character varying])::text[])))
);
CREATE UNIQUE INDEX feature_flags_key_key ON public.feature_flags USING btree (key);

-- Table: public.interview_answers
CREATE TABLE IF NOT EXISTS public.interview_answers (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL,
    question_id UUID NOT NULL,
    answer_text TEXT NOT NULL,
    input_mode VARCHAR(16) NOT NULL DEFAULT 'text'::character varying,
    score SMALLINT NOT NULL,
    rubric_scores JSONB NOT NULL,
    strengths JSONB NOT NULL,
    improvements JSONB NOT NULL,
    ideal_answer TEXT NOT NULL,
    model_used VARCHAR(64) NOT NULL DEFAULT 'claude'::character varying,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT interview_answers_question_id_fkey FOREIGN KEY (question_id) REFERENCES public.interview_questions(id) ON DELETE CASCADE,
    CONSTRAINT interview_answers_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.interview_sessions(id) ON DELETE CASCADE
);
CREATE INDEX idx_interview_answers_session ON public.interview_answers USING btree (session_id);

-- Table: public.interview_questions
CREATE TABLE IF NOT EXISTS public.interview_questions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL,
    order_index SMALLINT NOT NULL,
    category VARCHAR(64) NOT NULL,
    question_text TEXT NOT NULL,
    expected_competency VARCHAR(160) NOT NULL,
    sample_outline TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT interview_questions_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.interview_sessions(id) ON DELETE CASCADE
);
CREATE INDEX idx_interview_questions_session ON public.interview_questions USING btree (session_id, order_index);

-- Table: public.interview_sessions
CREATE TABLE IF NOT EXISTS public.interview_sessions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    target_role VARCHAR(160) NOT NULL,
    interview_type VARCHAR(32) NOT NULL,
    difficulty VARCHAR(24) NOT NULL DEFAULT 'mid'::character varying,
    language VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    status VARCHAR(24) NOT NULL DEFAULT 'in_progress'::character varying,
    overall_score SMALLINT,
    improvement_plan JSONB,
    model_used VARCHAR(64) NOT NULL DEFAULT 'gpt-5'::character varying,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ,
    PRIMARY KEY (id),
    CONSTRAINT interview_sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_interview_sessions_user_created ON public.interview_sessions USING btree (user_id, created_at);

-- Table: public.learning_items
CREATE TABLE IF NOT EXISTS public.learning_items (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    plan_id UUID NOT NULL,
    user_id UUID NOT NULL,
    item_type VARCHAR(24) NOT NULL,
    title VARCHAR(220) NOT NULL,
    provider VARCHAR(80) NOT NULL,
    target_skill VARCHAR(120) NOT NULL,
    difficulty VARCHAR(24) NOT NULL,
    estimated_hours SMALLINT NOT NULL,
    url VARCHAR(500) NOT NULL,
    rationale TEXT NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'todo'::character varying,
    click_count INTEGER NOT NULL DEFAULT 0,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT learning_items_plan_id_fkey FOREIGN KEY (plan_id) REFERENCES public.learning_plans(id) ON DELETE CASCADE
);
CREATE INDEX idx_learning_items_plan ON public.learning_items USING btree (plan_id);

-- Table: public.learning_plans
CREATE TABLE IF NOT EXISTS public.learning_plans (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    target_role VARCHAR(160) NOT NULL,
    language VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    summary TEXT NOT NULL,
    model_used VARCHAR(64) NOT NULL DEFAULT 'gemini'::character varying,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT learning_plans_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_learning_plans_user_created ON public.learning_plans USING btree (user_id, created_at);

-- Table: public.linkedin_imports
CREATE TABLE IF NOT EXISTS public.linkedin_imports (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    source_type VARCHAR(24) NOT NULL,
    linkedin_url VARCHAR(500),
    raw_char_count INTEGER NOT NULL DEFAULT 0,
    normalized_data JSONB NOT NULL,
    diff_summary JSONB NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'pending_sync'::character varying,
    synced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT linkedin_imports_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_linkedin_imports_user_created ON public.linkedin_imports USING btree (user_id, created_at);

-- Table: public.localized_content
CREATE TABLE IF NOT EXISTS public.localized_content (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    entity_type VARCHAR(48) NOT NULL,
    entity_id UUID NOT NULL,
    field_name VARCHAR(64) NOT NULL,
    locale VARCHAR(8) NOT NULL,
    value TEXT NOT NULL,
    source_version INTEGER NOT NULL DEFAULT 1,
    translation_status VARCHAR(24) NOT NULL DEFAULT 'ready'::character varying,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT uq_localized_content_entity_field_locale UNIQUE (entity_type, entity_id, field_name, locale),
    CONSTRAINT ck_localized_content_locale CHECK (((locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[]))),
    CONSTRAINT ck_localized_content_status CHECK (((translation_status)::text = ANY ((ARRAY['pending'::character varying, 'ready'::character varying, 'stale'::character varying, 'failed'::character varying, 'needs_review'::character varying])::text[])))
);
CREATE INDEX idx_localized_content_lookup ON public.localized_content USING btree (entity_type, entity_id, locale);
CREATE UNIQUE INDEX uq_localized_content_entity_field_locale ON public.localized_content USING btree (entity_type, entity_id, field_name, locale);

-- Table: public.orders
CREATE TABLE IF NOT EXISTS public.orders (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    order_code VARCHAR(40) NOT NULL,
    user_id UUID NOT NULL,
    plan_version_id UUID NOT NULL,
    plan_code VARCHAR(48) NOT NULL,
    amount_vnd INTEGER NOT NULL,
    currency VARCHAR(8) NOT NULL DEFAULT 'VND'::character varying,
    gateway_code VARCHAR(32) NOT NULL,
    payment_reference VARCHAR(64) NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'pending'::character varying,
    expires_at TIMESTAMPTZ,
    paid_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT orders_order_code_key UNIQUE (order_code),
    CONSTRAINT orders_payment_reference_key UNIQUE (payment_reference),
    CONSTRAINT orders_plan_version_id_fkey FOREIGN KEY (plan_version_id) REFERENCES public.plan_versions(id) ON DELETE RESTRICT,
    CONSTRAINT orders_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_orders_amount_non_negative CHECK ((amount_vnd >= 0)),
    CONSTRAINT ck_orders_status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'pending'::character varying, 'paid'::character varying, 'expired'::character varying, 'cancelled'::character varying, 'refunded'::character varying, 'disputed'::character varying])::text[])))
);
CREATE INDEX idx_orders_status_expires ON public.orders USING btree (status, expires_at);
CREATE INDEX idx_orders_user_created ON public.orders USING btree (user_id, created_at);
CREATE UNIQUE INDEX orders_order_code_key ON public.orders USING btree (order_code);
CREATE UNIQUE INDEX orders_payment_reference_key ON public.orders USING btree (payment_reference);

-- Table: public.payment_attempts
CREATE TABLE IF NOT EXISTS public.payment_attempts (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    order_id UUID NOT NULL,
    gateway_code VARCHAR(32) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    amount_vnd INTEGER NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'pending'::character varying,
    provider_txn_id VARCHAR(128),
    qr_payload TEXT,
    bank_snapshot JSONB NOT NULL DEFAULT '{}'::jsonb,
    error_code VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT payment_attempts_idempotency_key_key UNIQUE (idempotency_key),
    CONSTRAINT payment_attempts_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.orders(id) ON DELETE CASCADE,
    CONSTRAINT ck_payment_attempts_status CHECK (((status)::text = ANY ((ARRAY['initiated'::character varying, 'pending'::character varying, 'succeeded'::character varying, 'failed'::character varying, 'expired'::character varying, 'refunded'::character varying, 'disputed'::character varying])::text[])))
);
CREATE INDEX idx_payment_attempts_order ON public.payment_attempts USING btree (order_id, created_at);
CREATE UNIQUE INDEX payment_attempts_idempotency_key_key ON public.payment_attempts USING btree (idempotency_key);

-- Table: public.payment_webhook_inbox
CREATE TABLE IF NOT EXISTS public.payment_webhook_inbox (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    gateway_code VARCHAR(32) NOT NULL,
    event_id VARCHAR(128) NOT NULL,
    signature_valid BOOLEAN NOT NULL DEFAULT false,
    payload_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    processing_status VARCHAR(24) NOT NULL DEFAULT 'received'::character varying,
    error_message TEXT,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    processed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT payment_webhook_inbox_event_id_key UNIQUE (event_id),
    CONSTRAINT ck_payment_webhook_inbox_status CHECK (((processing_status)::text = ANY ((ARRAY['received'::character varying, 'processed'::character varying, 'ignored'::character varying, 'failed'::character varying])::text[])))
);
CREATE INDEX idx_payment_webhook_inbox_gateway_received ON public.payment_webhook_inbox USING btree (gateway_code, received_at);
CREATE UNIQUE INDEX payment_webhook_inbox_event_id_key ON public.payment_webhook_inbox USING btree (event_id);

-- Table: public.payments
CREATE TABLE IF NOT EXISTS public.payments (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    subscription_id UUID NOT NULL,
    gateway VARCHAR(20) NOT NULL,
    transaction_id VARCHAR(128),
    idempotency_key VARCHAR(128) NOT NULL,
    amount INTEGER NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'VND'::character varying,
    status VARCHAR(24) NOT NULL DEFAULT 'pending'::character varying,
    retry_count SMALLINT NOT NULL DEFAULT 0,
    raw_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    paid_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT payments_idempotency_key_key UNIQUE (idempotency_key),
    CONSTRAINT payments_transaction_id_key UNIQUE (transaction_id),
    CONSTRAINT payments_subscription_id_fkey FOREIGN KEY (subscription_id) REFERENCES public.subscriptions(id) ON DELETE CASCADE,
    CONSTRAINT payments_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_payments_transaction_id ON public.payments USING btree (transaction_id);
CREATE INDEX idx_payments_user_created ON public.payments USING btree (user_id, created_at);
CREATE UNIQUE INDEX payments_idempotency_key_key ON public.payments USING btree (idempotency_key);
CREATE UNIQUE INDEX payments_transaction_id_key ON public.payments USING btree (transaction_id);

-- Table: public.permissions
CREATE TABLE IF NOT EXISTS public.permissions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    code VARCHAR(80) NOT NULL,
    resource VARCHAR(48) NOT NULL,
    action VARCHAR(32) NOT NULL,
    scope VARCHAR(24) NOT NULL DEFAULT 'platform'::character varying,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT permissions_code_key UNIQUE (code),
    CONSTRAINT ck_permissions_scope CHECK (((scope)::text = ANY ((ARRAY['platform'::character varying, 'organization'::character varying, 'resource'::character varying])::text[])))
);
CREATE UNIQUE INDEX permissions_code_key ON public.permissions USING btree (code);

-- Table: public.plan_entitlements
CREATE TABLE IF NOT EXISTS public.plan_entitlements (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    plan_version_id UUID NOT NULL,
    feature_key VARCHAR(64) NOT NULL,
    is_enabled BOOLEAN NOT NULL DEFAULT false,
    quota_limit INTEGER,
    quota_period VARCHAR(24),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT uq_plan_entitlements_ver_feat UNIQUE (plan_version_id, feature_key),
    CONSTRAINT plan_entitlements_plan_version_id_fkey FOREIGN KEY (plan_version_id) REFERENCES public.plan_versions(id) ON DELETE CASCADE
);
CREATE INDEX idx_plan_entitlements_version ON public.plan_entitlements USING btree (plan_version_id);
CREATE UNIQUE INDEX uq_plan_entitlements_ver_feat ON public.plan_entitlements USING btree (plan_version_id, feature_key);

-- Table: public.plan_versions
CREATE TABLE IF NOT EXISTS public.plan_versions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    plan_code VARCHAR(48) NOT NULL,
    version_number INTEGER NOT NULL DEFAULT 1,
    status VARCHAR(24) NOT NULL DEFAULT 'draft'::character varying,
    name_vi VARCHAR(120) NOT NULL,
    name_en VARCHAR(120) NOT NULL,
    description_vi TEXT,
    description_en TEXT,
    billing_type VARCHAR(24) NOT NULL DEFAULT 'one_time'::character varying,
    price_vnd INTEGER NOT NULL DEFAULT 0,
    currency VARCHAR(3) NOT NULL DEFAULT 'VND'::character varying,
    duration_days INTEGER,
    ai_quota_limit INTEGER,
    is_featured BOOLEAN NOT NULL DEFAULT false,
    effective_at TIMESTAMPTZ,
    created_by UUID,
    submitted_by UUID,
    approved_by UUID,
    approved_at TIMESTAMPTZ,
    published_at TIMESTAMPTZ,
    archived_at TIMESTAMPTZ,
    change_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT uq_plan_versions_code_ver UNIQUE (plan_code, version_number),
    CONSTRAINT plan_versions_approved_by_fkey FOREIGN KEY (approved_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT plan_versions_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT plan_versions_submitted_by_fkey FOREIGN KEY (submitted_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT ck_plan_versions_billing_type CHECK (((billing_type)::text = ANY ((ARRAY['free'::character varying, 'one_time'::character varying, 'recurring'::character varying])::text[]))),
    CONSTRAINT ck_plan_versions_duration_positive CHECK (((duration_days IS NULL) OR (duration_days > 0))),
    CONSTRAINT ck_plan_versions_price_non_negative CHECK ((price_vnd >= 0)),
    CONSTRAINT ck_plan_versions_status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'pending_approval'::character varying, 'published'::character varying, 'archived'::character varying])::text[])))
);
CREATE INDEX idx_plan_versions_code_status ON public.plan_versions USING btree (plan_code, status);
CREATE UNIQUE INDEX uq_plan_versions_code_ver ON public.plan_versions USING btree (plan_code, version_number);

-- Table: public.portfolios
CREATE TABLE IF NOT EXISTS public.portfolios (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    resume_id UUID,
    template VARCHAR(32) NOT NULL,
    slug VARCHAR(120) NOT NULL,
    portfolio_url VARCHAR(500) NOT NULL,
    pdf_url VARCHAR(500),
    qr_url VARCHAR(500),
    content JSONB NOT NULL,
    is_published BOOLEAN NOT NULL DEFAULT true,
    model_used VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ,
    language VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    custom_domain VARCHAR(255),
    view_count INTEGER NOT NULL DEFAULT 0,
    qr_scan_count INTEGER NOT NULL DEFAULT 0,
    last_viewed_at TIMESTAMPTZ,
    PRIMARY KEY (id),
    CONSTRAINT portfolios_slug_key UNIQUE (slug),
    CONSTRAINT portfolios_resume_id_fkey FOREIGN KEY (resume_id) REFERENCES public.resumes(id) ON DELETE SET NULL,
    CONSTRAINT portfolios_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_portfolios_language CHECK (((language)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))
);
CREATE UNIQUE INDEX idx_portfolios_slug ON public.portfolios USING btree (slug);
CREATE INDEX idx_portfolios_user_id ON public.portfolios USING btree (user_id);
CREATE UNIQUE INDEX portfolios_slug_key ON public.portfolios USING btree (slug);
CREATE UNIQUE INDEX uq_portfolios_custom_domain ON public.portfolios USING btree (custom_domain) WHERE ((custom_domain IS NOT NULL) AND (deleted_at IS NULL));
CREATE UNIQUE INDEX uq_portfolios_user_language ON public.portfolios USING btree (user_id, language) WHERE (deleted_at IS NULL);

-- Table: public.quota_reservations
CREATE TABLE IF NOT EXISTS public.quota_reservations (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    feature VARCHAR(48) NOT NULL,
    billing_month VARCHAR(7) NOT NULL,
    units SMALLINT NOT NULL DEFAULT 1,
    status VARCHAR(24) NOT NULL DEFAULT 'reserved'::character varying,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT uq_quota_reservations_user_key UNIQUE (user_id, idempotency_key),
    CONSTRAINT quota_reservations_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_quota_reservations_status CHECK (((status)::text = ANY ((ARRAY['reserved'::character varying, 'committed'::character varying, 'released'::character varying])::text[])))
);
CREATE INDEX idx_quota_reservations_user_month ON public.quota_reservations USING btree (user_id, billing_month, status);
CREATE UNIQUE INDEX uq_quota_reservations_user_key ON public.quota_reservations USING btree (user_id, idempotency_key);

-- Table: public.reconciliation_items
CREATE TABLE IF NOT EXISTS public.reconciliation_items (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    order_id UUID NOT NULL,
    payment_attempt_id UUID,
    gateway_code VARCHAR(32) NOT NULL,
    bank_txn_id VARCHAR(128),
    expected_amount_vnd INTEGER NOT NULL,
    received_amount_vnd INTEGER,
    expected_reference VARCHAR(64) NOT NULL,
    received_reference VARCHAR(128),
    beneficiary_matched BOOLEAN NOT NULL DEFAULT false,
    mismatch_reason TEXT,
    status VARCHAR(24) NOT NULL DEFAULT 'pending'::character varying,
    submitted_by UUID,
    resolved_by UUID,
    resolution_note TEXT,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT reconciliation_items_bank_txn_id_key UNIQUE (bank_txn_id),
    CONSTRAINT reconciliation_items_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.orders(id) ON DELETE CASCADE,
    CONSTRAINT reconciliation_items_payment_attempt_id_fkey FOREIGN KEY (payment_attempt_id) REFERENCES public.payment_attempts(id) ON DELETE SET NULL,
    CONSTRAINT reconciliation_items_resolved_by_fkey FOREIGN KEY (resolved_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT reconciliation_items_submitted_by_fkey FOREIGN KEY (submitted_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT ck_reconciliation_items_status CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'matched'::character varying, 'mismatch'::character varying, 'approved'::character varying, 'rejected'::character varying, 'refunded'::character varying])::text[])))
);
CREATE INDEX idx_reconciliation_items_order ON public.reconciliation_items USING btree (order_id);
CREATE INDEX idx_reconciliation_items_status_created ON public.reconciliation_items USING btree (status, created_at);
CREATE UNIQUE INDEX reconciliation_items_bank_txn_id_key ON public.reconciliation_items USING btree (bank_txn_id);

-- Table: public.referral_accounts
CREATE TABLE IF NOT EXISTS public.referral_accounts (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    referral_code VARCHAR(32) NOT NULL,
    total_referrals INTEGER NOT NULL DEFAULT 0,
    total_premium_days_earned INTEGER NOT NULL DEFAULT 0,
    total_bonus_credits_earned INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT referral_accounts_referral_code_key UNIQUE (referral_code),
    CONSTRAINT referral_accounts_user_id_key UNIQUE (user_id),
    CONSTRAINT referral_accounts_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE UNIQUE INDEX idx_referral_accounts_code ON public.referral_accounts USING btree (referral_code);
CREATE UNIQUE INDEX referral_accounts_referral_code_key ON public.referral_accounts USING btree (referral_code);
CREATE UNIQUE INDEX referral_accounts_user_id_key ON public.referral_accounts USING btree (user_id);

-- Table: public.referrals
CREATE TABLE IF NOT EXISTS public.referrals (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    referrer_user_id UUID NOT NULL,
    referee_user_id UUID NOT NULL,
    referral_code VARCHAR(32) NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'rewarded'::character varying,
    referrer_premium_days INTEGER NOT NULL DEFAULT 7,
    referrer_bonus_credits INTEGER NOT NULL DEFAULT 5,
    referee_bonus_credits INTEGER NOT NULL DEFAULT 3,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT referrals_referee_user_id_key UNIQUE (referee_user_id),
    CONSTRAINT referrals_referee_user_id_fkey FOREIGN KEY (referee_user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT referrals_referrer_user_id_fkey FOREIGN KEY (referrer_user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_referrals_referrer ON public.referrals USING btree (referrer_user_id, created_at);
CREATE UNIQUE INDEX referrals_referee_user_id_key ON public.referrals USING btree (referee_user_id);

-- Table: public.resume_analysis
CREATE TABLE IF NOT EXISTS public.resume_analysis (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    resume_id UUID NOT NULL,
    user_id UUID NOT NULL,
    target_role VARCHAR(120),
    ats_score SMALLINT NOT NULL,
    score_breakdown JSONB NOT NULL,
    summary TEXT NOT NULL,
    extracted_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    strengths JSONB NOT NULL DEFAULT '[]'::jsonb,
    weaknesses JSONB NOT NULL DEFAULT '[]'::jsonb,
    recommendations JSONB NOT NULL DEFAULT '[]'::jsonb,
    model_used VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT resume_analysis_resume_id_fkey FOREIGN KEY (resume_id) REFERENCES public.resumes(id) ON DELETE CASCADE,
    CONSTRAINT resume_analysis_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_resume_analysis_ats_score CHECK (((ats_score >= 0) AND (ats_score <= 100)))
);
CREATE INDEX idx_resume_analysis_resume_id ON public.resume_analysis USING btree (resume_id);
CREATE INDEX idx_resume_analysis_user_created ON public.resume_analysis USING btree (user_id, created_at);

-- Table: public.resume_jd_matches
CREATE TABLE IF NOT EXISTS public.resume_jd_matches (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    resume_id UUID NOT NULL,
    job_title VARCHAR(160),
    job_description TEXT NOT NULL,
    language VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    match_score SMALLINT NOT NULL,
    summary TEXT NOT NULL,
    matched_keywords JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_keywords JSONB NOT NULL DEFAULT '[]'::jsonb,
    model_used VARCHAR(64) NOT NULL,
    latency_ms INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ,
    PRIMARY KEY (id),
    CONSTRAINT resume_jd_matches_resume_id_fkey FOREIGN KEY (resume_id) REFERENCES public.resumes(id) ON DELETE CASCADE,
    CONSTRAINT resume_jd_matches_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_resume_jd_matches_score CHECK (((match_score >= 0) AND (match_score <= 100)))
);
CREATE INDEX idx_resume_jd_matches_resume_created ON public.resume_jd_matches USING btree (resume_id, created_at);
CREATE INDEX idx_resume_jd_matches_user_created ON public.resume_jd_matches USING btree (user_id, created_at);

-- Table: public.resume_jd_suggestions
CREATE TABLE IF NOT EXISTS public.resume_jd_suggestions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    match_id UUID NOT NULL,
    user_id UUID NOT NULL,
    sort_order SMALLINT NOT NULL DEFAULT 0,
    section VARCHAR(80) NOT NULL,
    current_excerpt TEXT NOT NULL,
    suggested_rewrite TEXT NOT NULL,
    reason TEXT NOT NULL,
    target_profile_section VARCHAR(24),
    target_item_id UUID,
    target_label VARCHAR(320),
    sync_status VARCHAR(16) NOT NULL DEFAULT 'unsynced'::character varying,
    sync_mode VARCHAR(16),
    synced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ,
    PRIMARY KEY (id),
    CONSTRAINT resume_jd_suggestions_match_id_fkey FOREIGN KEY (match_id) REFERENCES public.resume_jd_matches(id) ON DELETE CASCADE,
    CONSTRAINT resume_jd_suggestions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_resume_jd_suggestions_sync_status CHECK (((sync_status)::text = ANY ((ARRAY['unsynced'::character varying, 'synced'::character varying])::text[])))
);
CREATE INDEX idx_resume_jd_suggestions_match ON public.resume_jd_suggestions USING btree (match_id, sort_order);

-- Table: public.resumes
CREATE TABLE IF NOT EXISTS public.resumes (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_url VARCHAR(500) NOT NULL,
    r2_object_key VARCHAR(500) NOT NULL,
    mime_type VARCHAR(120) NOT NULL,
    file_size_bytes INTEGER NOT NULL,
    parsed_text TEXT,
    parsed_sections JSONB NOT NULL DEFAULT '{}'::jsonb,
    parse_status VARCHAR(24) NOT NULL DEFAULT 'pending'::character varying,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ,
    PRIMARY KEY (id),
    CONSTRAINT resumes_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_resumes_user_created ON public.resumes USING btree (user_id, created_at);

-- Table: public.role_assignments
CREATE TABLE IF NOT EXISTS public.role_assignments (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL,
    role_id UUID NOT NULL,
    scope_type VARCHAR(24) NOT NULL DEFAULT 'platform'::character varying,
    scope_id UUID,
    granted_by UUID,
    is_active BOOLEAN NOT NULL DEFAULT true,
    revoked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT role_assignments_granted_by_fkey FOREIGN KEY (granted_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT role_assignments_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(id) ON DELETE CASCADE,
    CONSTRAINT role_assignments_subject_id_fkey FOREIGN KEY (subject_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_role_assignments_scope_type CHECK (((scope_type)::text = ANY ((ARRAY['platform'::character varying, 'organization'::character varying, 'resource'::character varying])::text[])))
);
CREATE INDEX idx_role_assignments_subject_active ON public.role_assignments USING btree (subject_id, is_active);

-- Table: public.role_permissions
CREATE TABLE IF NOT EXISTS public.role_permissions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    role_id UUID NOT NULL,
    permission_id UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT uq_role_permissions_pair UNIQUE (role_id, permission_id),
    CONSTRAINT role_permissions_permission_id_fkey FOREIGN KEY (permission_id) REFERENCES public.permissions(id) ON DELETE CASCADE,
    CONSTRAINT role_permissions_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(id) ON DELETE CASCADE
);
CREATE INDEX idx_role_permissions_role_id ON public.role_permissions USING btree (role_id);
CREATE UNIQUE INDEX uq_role_permissions_pair ON public.role_permissions USING btree (role_id, permission_id);

-- Table: public.roles
CREATE TABLE IF NOT EXISTS public.roles (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    code VARCHAR(48) NOT NULL,
    name_vi VARCHAR(120) NOT NULL,
    name_en VARCHAR(120) NOT NULL,
    description TEXT,
    is_system BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT roles_code_key UNIQUE (code)
);
CREATE UNIQUE INDEX roles_code_key ON public.roles USING btree (code);

-- Table: public.salary_reports
CREATE TABLE IF NOT EXISTS public.salary_reports (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    role_title VARCHAR(160) NOT NULL,
    seniority_level VARCHAR(32) NOT NULL,
    location VARCHAR(120) NOT NULL,
    language VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    currency VARCHAR(8) NOT NULL DEFAULT 'VND'::character varying,
    min_monthly INTEGER NOT NULL,
    median_monthly INTEGER NOT NULL,
    p75_monthly INTEGER NOT NULL,
    max_monthly INTEGER NOT NULL,
    market_summary TEXT NOT NULL,
    promotion_forecast JSONB NOT NULL,
    compensation_trends JSONB NOT NULL,
    negotiation_tips JSONB NOT NULL,
    model_used VARCHAR(64) NOT NULL DEFAULT 'gemini'::character varying,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT salary_reports_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_salary_reports_user_created ON public.salary_reports USING btree (user_id, created_at);

-- Table: public.skill_gaps
CREATE TABLE IF NOT EXISTS public.skill_gaps (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    roadmap_id UUID,
    current_role VARCHAR(120) NOT NULL,
    target_role VARCHAR(120) NOT NULL,
    readiness_score SMALLINT NOT NULL,
    matched_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    certification_suggestions JSONB NOT NULL DEFAULT '[]'::jsonb,
    model_used VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT skill_gaps_roadmap_id_fkey FOREIGN KEY (roadmap_id) REFERENCES public.career_roadmaps(id) ON DELETE SET NULL,
    CONSTRAINT skill_gaps_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_skill_gaps_readiness_score CHECK (((readiness_score >= 0) AND (readiness_score <= 100)))
);
CREATE INDEX idx_skill_gaps_user_created ON public.skill_gaps USING btree (user_id, created_at);

-- Table: public.skill_roi_items
CREATE TABLE IF NOT EXISTS public.skill_roi_items (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    report_id UUID NOT NULL,
    skill_name VARCHAR(120) NOT NULL,
    estimated_uplift_pct SMALLINT NOT NULL,
    estimated_uplift_monthly INTEGER NOT NULL,
    learning_months SMALLINT NOT NULL,
    demand_score SMALLINT NOT NULL,
    rationale TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT skill_roi_items_report_id_fkey FOREIGN KEY (report_id) REFERENCES public.salary_reports(id) ON DELETE CASCADE
);
CREATE INDEX idx_skill_roi_report ON public.skill_roi_items USING btree (report_id);

-- Table: public.skills
CREATE TABLE IF NOT EXISTS public.skills (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    normalized_name VARCHAR(100) NOT NULL,
    category VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT skills_name_key UNIQUE (name),
    CONSTRAINT skills_normalized_name_key UNIQUE (normalized_name)
);
CREATE INDEX idx_skills_normalized_name ON public.skills USING btree (normalized_name);
CREATE UNIQUE INDEX skills_name_key ON public.skills USING btree (name);
CREATE UNIQUE INDEX skills_normalized_name_key ON public.skills USING btree (normalized_name);

-- Table: public.subscriptions
CREATE TABLE IF NOT EXISTS public.subscriptions (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    plan VARCHAR(20) NOT NULL DEFAULT 'free'::character varying,
    status VARCHAR(20) NOT NULL DEFAULT 'active'::character varying,
    ai_quota_limit INTEGER DEFAULT 5,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    billing_tier VARCHAR(32) NOT NULL DEFAULT 'free'::character varying,
    bonus_ai_credits INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT subscriptions_user_id_key UNIQUE (user_id),
    CONSTRAINT subscriptions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_subscriptions_billing_tier CHECK (((billing_tier)::text = ANY ((ARRAY['free'::character varying, 'job_hunt_pass'::character varying, 'monthly_premium'::character varying, 'professional'::character varying])::text[])))
);
CREATE INDEX idx_subscriptions_status_expires ON public.subscriptions USING btree (status, expires_at);
CREATE UNIQUE INDEX subscriptions_user_id_key ON public.subscriptions USING btree (user_id);

-- Table: public.taxonomy_aliases
CREATE TABLE IF NOT EXISTS public.taxonomy_aliases (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    old_code VARCHAR(64) NOT NULL,
    canonical_code VARCHAR(64) NOT NULL,
    alias_vi VARCHAR(200),
    alias_en VARCHAR(200),
    reason TEXT,
    effective_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_by UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT taxonomy_aliases_old_code_key UNIQUE (old_code),
    CONSTRAINT taxonomy_aliases_canonical_code_fkey FOREIGN KEY (canonical_code) REFERENCES public.taxonomy_nodes(code) ON DELETE CASCADE,
    CONSTRAINT taxonomy_aliases_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id) ON DELETE SET NULL
);
CREATE INDEX idx_taxonomy_aliases_canonical ON public.taxonomy_aliases USING btree (canonical_code);
CREATE UNIQUE INDEX taxonomy_aliases_old_code_key ON public.taxonomy_aliases USING btree (old_code);

-- Table: public.taxonomy_nodes
CREATE TABLE IF NOT EXISTS public.taxonomy_nodes (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    code VARCHAR(64) NOT NULL,
    level SMALLINT NOT NULL,
    parent_code VARCHAR(64),
    name_vi VARCHAR(200) NOT NULL,
    name_en VARCHAR(200) NOT NULL,
    description_vi TEXT,
    description_en TEXT,
    legacy_user_class VARCHAR(32) NOT NULL DEFAULT 'engineer'::character varying,
    sort_order INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT true,
    version INTEGER NOT NULL DEFAULT 1,
    effective_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT taxonomy_nodes_code_key UNIQUE (code),
    CONSTRAINT taxonomy_nodes_parent_code_fkey FOREIGN KEY (parent_code) REFERENCES public.taxonomy_nodes(code) ON DELETE RESTRICT,
    CONSTRAINT ck_taxonomy_nodes_level CHECK ((level = ANY (ARRAY[1, 2, 3]))),
    CONSTRAINT ck_taxonomy_nodes_parent_level CHECK ((((level = 1) AND (parent_code IS NULL)) OR ((level = ANY (ARRAY[2, 3])) AND (parent_code IS NOT NULL))))
);
CREATE INDEX idx_taxonomy_nodes_active ON public.taxonomy_nodes USING btree (is_active, deleted_at);
CREATE INDEX idx_taxonomy_nodes_level_parent ON public.taxonomy_nodes USING btree (level, parent_code, sort_order);
CREATE UNIQUE INDEX taxonomy_nodes_code_key ON public.taxonomy_nodes USING btree (code);

-- Table: public.translation_jobs
CREATE TABLE IF NOT EXISTS public.translation_jobs (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    entity_type VARCHAR(48) NOT NULL,
    entity_id UUID NOT NULL,
    field_name VARCHAR(64) NOT NULL,
    source_locale VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    target_locale VARCHAR(8) NOT NULL DEFAULT 'en'::character varying,
    source_version INTEGER NOT NULL DEFAULT 1,
    status VARCHAR(24) NOT NULL DEFAULT 'pending'::character varying,
    attempts INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL DEFAULT 3,
    error_code VARCHAR(64),
    error_message TEXT,
    is_sensitive BOOLEAN NOT NULL DEFAULT false,
    requested_by UUID,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT translation_jobs_requested_by_fkey FOREIGN KEY (requested_by) REFERENCES public.users(id) ON DELETE SET NULL,
    CONSTRAINT ck_translation_jobs_src_locale CHECK (((source_locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[]))),
    CONSTRAINT ck_translation_jobs_status CHECK (((status)::text = ANY ((ARRAY['pending'::character varying, 'ready'::character varying, 'stale'::character varying, 'failed'::character varying, 'needs_review'::character varying])::text[]))),
    CONSTRAINT ck_translation_jobs_tgt_locale CHECK (((target_locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))
);
CREATE INDEX idx_translation_jobs_entity ON public.translation_jobs USING btree (entity_type, entity_id, field_name);
CREATE INDEX idx_translation_jobs_status_created ON public.translation_jobs USING btree (status, created_at);

-- Table: public.user_profiles
CREATE TABLE IF NOT EXISTS public.user_profiles (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    title VARCHAR(200),
    current_role VARCHAR(120),
    target_role VARCHAR(120),
    location VARCHAR(120),
    bio TEXT,
    linkedin_url VARCHAR(500),
    github_url VARCHAR(500),
    completeness_score SMALLINT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    avatar_url VARCHAR(500),
    avatar_object_key VARCHAR(500),
    industry_group_code VARCHAR(64),
    industry_sector_code VARCHAR(64),
    specialization_code VARCHAR(64),
    preferred_locale VARCHAR(8) NOT NULL DEFAULT 'vi'::character varying,
    bilingual_auto_translate_consent BOOLEAN NOT NULL DEFAULT false,
    PRIMARY KEY (id),
    CONSTRAINT user_profiles_user_id_key UNIQUE (user_id),
    CONSTRAINT user_profiles_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT ck_user_profiles_preferred_locale CHECK (((preferred_locale)::text = ANY ((ARRAY['vi'::character varying, 'en'::character varying])::text[])))
);
CREATE INDEX idx_user_profiles_taxonomy ON public.user_profiles USING btree (industry_group_code, industry_sector_code, specialization_code) WHERE (specialization_code IS NOT NULL);
CREATE UNIQUE INDEX user_profiles_user_id_key ON public.user_profiles USING btree (user_id);

-- Table: public.user_skills
CREATE TABLE IF NOT EXISTS public.user_skills (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    skill_id UUID NOT NULL,
    proficiency VARCHAR(20) NOT NULL,
    years_of_experience NUMERIC(4,1) NOT NULL DEFAULT 0.0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id),
    CONSTRAINT uq_user_skills_user_skill UNIQUE (user_id, skill_id),
    CONSTRAINT user_skills_skill_id_fkey FOREIGN KEY (skill_id) REFERENCES public.skills(id) ON DELETE CASCADE,
    CONSTRAINT user_skills_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_user_skills_user_id ON public.user_skills USING btree (user_id);
CREATE UNIQUE INDEX uq_user_skills_user_skill ON public.user_skills USING btree (user_id, skill_id);

-- Table: public.users
CREATE TABLE IF NOT EXISTS public.users (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    supabase_uid UUID,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255),
    full_name VARCHAR(150) NOT NULL,
    user_class VARCHAR(32) NOT NULL,
    email_verified BOOLEAN NOT NULL DEFAULT false,
    is_active BOOLEAN NOT NULL DEFAULT true,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ,
    PRIMARY KEY (id),
    CONSTRAINT users_email_key UNIQUE (email),
    CONSTRAINT users_supabase_uid_key UNIQUE (supabase_uid)
);
CREATE INDEX idx_users_email ON public.users USING btree (email);
CREATE INDEX idx_users_supabase_uid ON public.users USING btree (supabase_uid);
CREATE UNIQUE INDEX users_email_key ON public.users USING btree (email);
CREATE UNIQUE INDEX users_supabase_uid_key ON public.users USING btree (supabase_uid);
