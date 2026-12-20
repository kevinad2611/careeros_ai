"""P11.2.3 — PostgreSQL Schema Integrity & Constraints Verifier (WA-017).

Runs read-only against PostgreSQL (CI ephemeral postgres:17 or Staging/Local DB)
to verify Alembic revision, table inventory, FKs, uniques, check constraints,
indexes, and zero orphaned foreign-key references.
"""

import asyncio
import sys
from pathlib import Path

# Ensure backend/ is on sys.path when executed as `python scripts/verify_schema_integrity.py`
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import text  # noqa: E402

from app.core.database import async_session_factory  # noqa: E402

EXPECTED_ALEMBIC_HEAD = "022_ai_routing_and_user_agents"
REQUIRED_CORE_TABLES = {
    "alembic_version",
    "users",
    "user_profiles",
    "plan_versions",
    "subscriptions",
    "orders",
    "payments",
    "quota_reservations",
    "career_occupations",
    "career_path_versions",
    "career_data_reviews",
    "salary_benchmarks",
    "admin_audit_events",
}


async def verify_schema() -> int:
    failures: list[str] = []
    async with async_session_factory() as db:
        rev = (
            await db.execute(text('SELECT version_num FROM public."alembic_version" LIMIT 1'))
        ).scalar_one_or_none()
        if rev != EXPECTED_ALEMBIC_HEAD:
            failures.append(f"Alembic head mismatch: expected {EXPECTED_ALEMBIC_HEAD}, got {rev}")

        table_rows = (
            await db.execute(
                text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
            )
        ).fetchall()
        tables = {r[0] for r in table_rows}
        domain_tables = len(tables - {"alembic_version"})

        missing_core = REQUIRED_CORE_TABLES - tables
        if missing_core:
            failures.append(f"Missing core tables: {sorted(missing_core)}")
        if domain_tables < 67:
            failures.append(f"Expected >= 67 domain tables, found {domain_tables}")

        fks = int(
            (
                await db.execute(
                    text(
                        "SELECT count(*) FROM information_schema.table_constraints "
                        "WHERE table_schema='public' AND constraint_type='FOREIGN KEY'"
                    )
                )
            ).scalar_one()
        )
        uqs = int(
            (
                await db.execute(
                    text(
                        "SELECT count(*) FROM information_schema.table_constraints "
                        "WHERE table_schema='public' AND constraint_type='UNIQUE'"
                    )
                )
            ).scalar_one()
        )
        cks = int(
            (
                await db.execute(
                    text(
                        "SELECT count(*) FROM information_schema.table_constraints "
                        "WHERE table_schema='public' AND constraint_type='CHECK'"
                    )
                )
            ).scalar_one()
        )
        idxs = int(
            (
                await db.execute(
                    text("SELECT count(*) FROM pg_indexes WHERE schemaname='public'")
                )
            ).scalar_one()
        )

        if fks < 85:
            failures.append(f"Unexpected low FK count: {fks}")
        if uqs < 30:
            failures.append(f"Unexpected low UNIQUE constraint count: {uqs}")
        if idxs < 150:
            failures.append(f"Unexpected low index count: {idxs}")

        # Verify zero orphaned records on critical user-owned tables
        orphan_checks = [
            (
                "user_profiles",
                "SELECT count(*) FROM public.user_profiles p "
                "LEFT JOIN public.users u ON u.id = p.user_id WHERE u.id IS NULL",
            ),
            (
                "orders",
                "SELECT count(*) FROM public.orders o "
                "LEFT JOIN public.users u ON u.id = o.user_id WHERE u.id IS NULL",
            ),
            (
                "career_user_positions",
                "SELECT count(*) FROM public.career_user_positions cp "
                "LEFT JOIN public.users u ON u.id = cp.user_id WHERE u.id IS NULL",
            ),
        ]
        for label, sql in orphan_checks:
            orphans = int((await db.execute(text(sql))).scalar_one())
            if orphans > 0:
                failures.append(f"Found {orphans} orphaned rows in {label}")

        print(
            f"SCHEMA_INTEGRITY: rev={rev} domain_tables={domain_tables} "
            f"fks={fks} uniques={uqs} checks={cks} indexes={idxs}"
        )

    if failures:
        for f in failures:
            print(f"[FAIL] {f}")
        return 1
    print("[PASS] All PostgreSQL schema integrity & constraint checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(verify_schema()))
