from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base
from app.modules.admin import models as admin_models  # noqa: F401
from app.modules.ai_gateway import models as ai_gateway_models  # noqa: F401
from app.modules.analytics import models as analytics_models  # noqa: F401
from app.modules.audit import models as audit_models  # noqa: F401
from app.modules.auth import models as auth_models  # noqa: F401
from app.modules.billing import models as billing_models  # noqa: F401
from app.modules.career import models as career_models  # noqa: F401
from app.modules.catalog import models as catalog_models  # noqa: F401
from app.modules.employer import models as employer_models  # noqa: F401
from app.modules.i18n import models as i18n_models  # noqa: F401
from app.modules.interview import models as interview_models  # noqa: F401
from app.modules.learning import models as learning_models  # noqa: F401
from app.modules.linkedin import models as linkedin_models  # noqa: F401
from app.modules.location import models as location_models  # noqa: F401
from app.modules.portfolio import models as portfolio_models  # noqa: F401
from app.modules.profile import models as profile_models  # noqa: F401
from app.modules.referral import models as referral_models  # noqa: F401
from app.modules.resume import models as resume_models  # noqa: F401
from app.modules.salary import models as salary_models  # noqa: F401
from app.modules.subscription import models as subscription_models  # noqa: F401
from app.modules.taxonomy import models as taxonomy_models  # noqa: F401
from app.modules.worker_dossier import models as worker_dossier_models  # noqa: F401

EXPECTED_TABLES = {
    # MVP v1.0 (16 tables)
    "users",
    "user_profiles",
    "experiences",
    "educations",
    "certifications",
    "skills",
    "user_skills",
    "resumes",
    "resume_analysis",
    "portfolios",
    "career_roadmaps",
    "skill_gaps",
    "subscriptions",
    "payments",
    "ai_usage_logs",
    "audit_logs",
    # Growth v2.1 (14 tables)
    "interview_sessions",
    "interview_questions",
    "interview_answers",
    "salary_reports",
    "skill_roi_items",
    "cover_letters",
    "linkedin_imports",
    "career_health_scores",
    "career_goals",
    "analytics_events",
    "learning_plans",
    "learning_items",
    "referral_accounts",
    "referrals",
    # P8.13 Persisted JD Match history (2 tables, migration 013)
    "resume_jd_matches",
    "resume_jd_suggestions",
    # CP-1.1 Enterprise Control Panel RBAC, Audit & Dynamic Config (8 tables, migration 014)
    "roles",
    "permissions",
    "role_permissions",
    "role_assignments",
    "admin_audit_events",
    "feature_flags",
    "config_versions",
    "approval_requests",
    # CP-2.1 Plan Catalog Versioning, Entitlements & Quota Ledger (3 tables, migration 015)
    "plan_versions",
    "plan_entitlements",
    "quota_reservations",
    # CP-3.1 Vietcombank P0 Payment Orchestration & Reconciliation (4 tables, migration 016)
    "orders",
    "payment_attempts",
    "payment_webhook_inbox",
    "reconciliation_items",
    # CP-4.1 Bilingual Content Engine (2 tables, migration 017)
    "localized_content",
    "translation_jobs",
    # P9.10 Master Data Career Taxonomy (2 tables, migration 018)
    "taxonomy_nodes",
    "taxonomy_aliases",
    # Wave 1 Cross-Industry Career Domain Core (7 tables, migration 019)
    "career_occupations",
    "occupation_specializations",
    "occupation_sources",
    "job_roles",
    "job_levels",
    "occupation_roles",
    "career_user_positions",
    # Wave 2 Career Intelligence: Paths, Competencies & Regulatory Rules (7 tables, migration 020)
    "skill_rubrics",
    "role_skills",
    "career_path_versions",
    "career_path_nodes",
    "career_path_edges",
    "transition_requirements",
    "regulatory_rules",
    # Wave 3 Governance & Sourced Salary Benchmarks (2 tables, migration 021)
    "career_data_reviews",
    "salary_benchmarks",
    # Hybrid Ollama/BYOK Dynamic AI Routing & Encrypted Vault (3 tables, migration 022)
    "ai_provider_catalog",
    "ai_feature_routes",
    "user_ai_configs",
    # Phase 12 Stage 1: Vietnam 2-Tier Administrative Locations & KCN (3 tables, migration 023)
    "vn_admin_provinces",
    "vn_admin_wards",
    "vn_industrial_zones",
    # Phase 12 Stage 2: Worker Dossier & Encrypted CCCD Vault metadata (1 table, migration 024)
    "worker_dossiers",
    # Phase 12 Stage 3-6: Employer KYC, Team RBAC, Jobs, B2B Billing & Invitations (7 tables)
    "employer_accounts",
    "employer_members",
    "employer_job_postings",
    "employer_b2b_plans",
    "employer_wallets",
    "employer_b2b_orders",
    "interview_invitations",
}


def test_all_16_ddd_tables_registered() -> None:
    registered = set(Base.metadata.tables.keys())
    assert registered == EXPECTED_TABLES
    assert len(registered) == 81


def test_every_table_uses_uuid_primary_key_and_utc_created_at() -> None:
    for table_name, table in Base.metadata.tables.items():
        pk_columns = list(table.primary_key.columns)
        assert len(pk_columns) == 1, f"{table_name} must have a single-column primary key"
        assert isinstance(pk_columns[0].type, UUID), f"{table_name}.id must be UUID"

        assert "created_at" in table.c, f"{table_name} must include created_at"
        assert table.c.created_at.type.timezone is True, f"{table_name}.created_at must be UTC"


def test_key_constraints_and_jsonb_columns() -> None:
    resume_analysis = Base.metadata.tables["resume_analysis"]
    assert isinstance(resume_analysis.c.recommendations.type, JSONB)
    assert isinstance(resume_analysis.c.score_breakdown.type, JSONB)
    assert any(
        "ats_score" in str(c.sqltext) for c in resume_analysis.constraints if hasattr(c, "sqltext")
    )

    skill_gaps = Base.metadata.tables["skill_gaps"]
    assert isinstance(skill_gaps.c.missing_skills.type, JSONB)
    assert any(
        "readiness_score" in str(c.sqltext) for c in skill_gaps.constraints if hasattr(c, "sqltext")
    )

    portfolios = Base.metadata.tables["portfolios"]
    assert {"portfolio_url", "pdf_url", "qr_url", "slug", "template"}.issubset(
        set(portfolios.c.keys())
    )

    ai_usage_logs = Base.metadata.tables["ai_usage_logs"]
    index_names = {idx.name for idx in ai_usage_logs.indexes}
    assert "idx_ai_usage_user_month_status" in index_names

    audit_logs = Base.metadata.tables["audit_logs"]
    assert "metadata" in audit_logs.c
    assert isinstance(audit_logs.c.metadata.type, JSONB)
