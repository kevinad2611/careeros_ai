"""Idempotent CLI bootstrap for RBAC roles/permissions, default feature flags & Super Admin.

Usage:
    BOOTSTRAP_SUPER_ADMIN_EMAIL="admin@careeros.ai" python -m app.modules.admin.bootstrap_admin
"""

import asyncio
import os
import uuid
from datetime import UTC, datetime

from sqlalchemy import select

from app.core.database import async_session_factory
from app.modules.admin.models import Role, RoleAssignment
from app.modules.admin.rbac import ensure_rbac_seeded, record_admin_audit
from app.modules.auth.models import User
from app.modules.catalog.service import PlanCatalogService
from app.modules.taxonomy.service import TaxonomyMasterService


async def bootstrap() -> None:
    email = (os.getenv("BOOTSTRAP_SUPER_ADMIN_EMAIL") or "").strip().lower()
    async with async_session_factory() as db:
        await ensure_rbac_seeded(db)
        await PlanCatalogService.ensure_default_plans_seeded(db)
        await TaxonomyMasterService.ensure_default_taxonomy_seeded(db)
        print(
            "[OK] Seeded 6 RBAC roles, 21 permissions, 7 flags, "
            "4 v1 commercial plans & 77 taxonomy nodes."
        )

        if email:
            user = await db.scalar(
                select(User).where(User.email.ilike(email), User.deleted_at.is_(None))
            )
            if user is None:
                print(f"[WARN] User '{email}' not found in public.users; skipping role grant.")
            else:
                super_role = await db.scalar(select(Role).where(Role.code == "super_admin"))
                assert super_role is not None
                existing = await db.scalar(
                    select(RoleAssignment).where(
                        RoleAssignment.subject_id == user.id,
                        RoleAssignment.role_id == super_role.id,
                        RoleAssignment.scope_type == "platform",
                        RoleAssignment.is_active.is_(True),
                    )
                )
                if existing is None:
                    now = datetime.now(UTC)
                    assignment = RoleAssignment(
                        id=uuid.uuid4(),
                        subject_id=user.id,
                        role_id=super_role.id,
                        scope_type="platform",
                        is_active=True,
                        created_at=now,
                        updated_at=now,
                    )
                    db.add(assignment)
                    await record_admin_audit(
                        db,
                        actor=None,
                        actor_roles=["system_bootstrap"],
                        action="rbac.bootstrap_super_admin",
                        resource_type="role_assignment",
                        resource_id=str(assignment.id),
                        after={"subject_email": user.email, "role_code": "super_admin"},
                        reason="Initial Super Admin bootstrap via CLI",
                    )
                    print(f"[OK] Granted super_admin to {user.email}.")
                else:
                    print(f"[OK] {user.email} already holds active super_admin.")
        await db.commit()


if __name__ == "__main__":
    asyncio.run(bootstrap())
