"""Phase 11 Wave A — CI/CD Governance, Credential Isolation & Migration Chain Tests."""

from pathlib import Path

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import CheckConstraint, Column, Integer, MetaData, Table, create_engine
from sqlalchemy.exc import IntegrityError

REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]


def test_wa003_no_npm_install_fallback_in_ci_or_dockerfile() -> None:
    ci_text = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    df_text = (REPO_ROOT / "frontend" / "Dockerfile").read_text(encoding="utf-8")
    assert "npm ci || npm install" not in ci_text
    assert "npm ci || npm install" not in df_text
    assert "npm ci" in ci_text
    assert "npm ci" in df_text


def test_wa011_wa012_release_workflow_gates_ci_concurrency_and_immutable_digests() -> None:
    deploy_text = (REPO_ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
    assert "branches: [main]" not in deploy_text
    assert "uses: ./.github/workflows/ci.yml" in deploy_text
    assert "needs: [verify-release-gate]" in deploy_text
    assert "cancel-in-progress: false" in deploy_text
    assert "outputs.digest" in deploy_text
    assert "environment: production" in deploy_text
    assert "trivy-action" in deploy_text


def test_wa022_ci_workflow_has_zero_production_credentials_and_least_privilege() -> None:
    ci_text = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "permissions:\n  contents: read" in ci_text
    assert "postgres:17-alpine" in ci_text
    assert "alembic upgrade head" in ci_text
    assert "alembic check" in ci_text
    assert "gitleaks" in ci_text
    assert "pip-audit" in ci_text
    assert "npm audit" in ci_text
    # Ensure no production secrets or real Supabase hostnames are referenced in CI
    for forbidden in ("supabase.co", "PAYOS_API_KEY", "HETZNER_SSH_KEY", "BACKUP_ENCRYPTION_KEY"):
        assert forbidden not in ci_text


def test_wa015_alembic_single_head_and_linear_018_to_021_chain() -> None:
    alembic_cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    script = ScriptDirectory.from_config(alembic_cfg)
    heads = script.get_heads()
    assert heads == ["031_employer_kyc_gpkd"]

    revs = [rev.revision for rev in script.walk_revisions()]
    assert revs[0] == "031_employer_kyc_gpkd"
    assert revs[1] == "030_invitation_employment_ended"
    assert revs[2] == "029_invitation_hired_start_date"
    assert revs[3] == "028_employer_members_rbac"
    assert revs[4] == "027_employer_b2b_billing"
    assert revs[5] == "026_employer_job_postings"
    assert revs[6] == "025_employer_portal_invites"
    assert revs[7] == "024_worker_dossier_pii_vault"
    assert revs[8] == "023_vn_locations_and_residency"
    assert revs[9] == "022_ai_routing_and_user_agents"
    assert revs[10] == "021_career_governance_reviews"
    assert revs[11] == "020_career_paths_competencies"
    assert revs[12] == "019_career_occupations_core"
    assert revs[13] == "018_taxonomy_master_data"
    assert "022_organization_foundation" not in revs


def test_wa019_transactional_constraint_failure_rolls_back_cleanly() -> None:
    """Controlled negative test: mid-migration constraint violation rolls back atomically."""
    engine = create_engine("sqlite:///:memory:")
    meta = MetaData()
    tbl = Table(
        "t_recovery_probe",
        meta,
        Column("id", Integer, primary_key=True),
        Column("amount", Integer, CheckConstraint("amount >= 0"), nullable=False),
    )
    meta.create_all(engine)

    with engine.begin() as conn:
        conn.execute(tbl.insert().values(id=1, amount=100))

    # Simulate a failing migration step inside a transaction
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(tbl.insert().values(id=2, amount=200))
        conn.execute(tbl.insert().values(id=3, amount=-50))  # violates CHECK

    # Verify atomic rollback preserved only the pre-failure state (id=1)
    with engine.connect() as conn:
        rows = conn.execute(tbl.select().order_by(tbl.c.id)).fetchall()
    assert rows == [(1, 100)]


def test_p11_2_6_rollback_script_blocks_automatic_db_downgrade() -> None:
    rb_text = (REPO_ROOT / "infra" / "scripts" / "rollback_release.sh").read_text(encoding="utf-8")
    assert "--downgrade-db" in rb_text
    assert "[BLOCKED]" in rb_text
    assert "alembic downgrade" not in rb_text
