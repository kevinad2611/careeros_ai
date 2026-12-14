import uuid
from datetime import UTC, datetime, timedelta

from fastapi import status
from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.models import (
    AdminAuditEvent,
    ConfigVersion,
    FeatureFlag,
    Permission,
    Role,
    RoleAssignment,
    RolePermission,
)
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.admin.schemas import (
    AdminAuditEventItem,
    AdminAuditListResponse,
    AdminDashboardSummaryResponse,
    AdminUserListItem,
    AdminUserListResponse,
    AssignRoleRequest,
    ConfigVersionItem,
    CreateConfigVersionRequest,
    FeatureFlagItem,
    OperationalAlertItem,
    RevokeRoleRequest,
    RoleAssignmentItem,
    RoleSummary,
    RollbackRequest,
    ToggleFeatureFlagRequest,
    UpsertFeatureFlagRequest,
)
from app.modules.ai_gateway.models import AIUsageLog
from app.modules.auth.models import User
from app.modules.subscription.models import Payment, Subscription


class AdminService:
    """Enterprise Control Panel application service (RBAC, Dashboard, Flags, Config, Audit)."""

    @staticmethod
    async def get_dashboard_summary(db: AsyncSession) -> AdminDashboardSummaryResponse:
        now = datetime.now(UTC)
        since_30d = now - timedelta(days=30)
        since_24h = now - timedelta(hours=24)
        month_key = now.strftime("%Y-%m")

        total_users = int(
            (await db.scalar(select(func.count(User.id)).where(User.deleted_at.is_(None)))) or 0
        )
        active_users_30d = int(
            (
                await db.scalar(
                    select(func.count(User.id)).where(
                        User.deleted_at.is_(None),
                        or_(User.last_login_at >= since_30d, User.created_at >= since_30d),
                    )
                )
            )
            or 0
        )

        # Net revenue counts ONLY confirmed paid/succeeded transactions (NEVER pending)
        net_revenue_vnd = int(
            (
                await db.scalar(
                    select(func.coalesce(func.sum(Payment.amount), 0)).where(
                        Payment.status == "succeeded"
                    )
                )
            )
            or 0
        )
        pending_payments_count = int(
            (await db.scalar(select(func.count(Payment.id)).where(Payment.status == "pending")))
            or 0
        )

        tier_rows = (
            await db.execute(
                select(Subscription.billing_tier, func.count(Subscription.id))
                .where(Subscription.status == "active")
                .group_by(Subscription.billing_tier)
            )
        ).all()
        subscriptions_by_tier = {str(t): int(c) for t, c in tier_rows}

        ai_cost_month = float(
            (
                await db.scalar(
                    select(func.coalesce(func.sum(AIUsageLog.cost), 0)).where(
                        AIUsageLog.billing_month == month_key
                    )
                )
            )
            or 0.0
        )
        ai_requests_month = int(
            (
                await db.scalar(
                    select(func.count(AIUsageLog.id)).where(
                        AIUsageLog.billing_month == month_key,
                        AIUsageLog.status == "succeeded",
                    )
                )
            )
            or 0
        )
        system_errors_24h = int(
            (
                await db.scalar(
                    select(func.count(AIUsageLog.id)).where(
                        AIUsageLog.created_at >= since_24h,
                        AIUsageLog.status == "failed",
                    )
                )
            )
            or 0
        )

        alerts: list[OperationalAlertItem] = []
        if pending_payments_count > 0:
            alerts.append(
                OperationalAlertItem(
                    severity="warning",
                    code="PENDING_PAYMENTS",
                    message_vi=(
                        f"Có {pending_payments_count} giao dịch đang chờ xác nhận/đối soát."
                    ),
                    message_en=(
                        f"{pending_payments_count} payment transaction(s) pending verification."
                    ),
                )
            )
        if system_errors_24h >= 5:
            alerts.append(
                OperationalAlertItem(
                    severity="critical",
                    code="AI_ERROR_SPIKE",
                    message_vi=f"Phát hiện {system_errors_24h} lỗi AI Gateway trong 24 giờ qua.",
                    message_en=f"Detected {system_errors_24h} AI Gateway failures in the last 24h.",
                )
            )

        return AdminDashboardSummaryResponse(
            total_users=total_users,
            active_users_30d=active_users_30d,
            net_revenue_vnd=net_revenue_vnd,
            pending_payments_count=pending_payments_count,
            subscriptions_by_tier=subscriptions_by_tier,
            ai_cost_month_usd=round(ai_cost_month, 4),
            ai_requests_month=ai_requests_month,
            system_errors_24h=system_errors_24h,
            operational_alerts=alerts,
        )

    @staticmethod
    async def list_roles(db: AsyncSession) -> list[RoleSummary]:
        roles = list((await db.scalars(select(Role).order_by(Role.code))).all())
        rp_rows = (
            await db.execute(
                select(RolePermission.role_id, Permission.code).join(
                    Permission, Permission.id == RolePermission.permission_id
                )
            )
        ).all()
        by_role: dict[uuid.UUID, list[str]] = {}
        for rid, pcode in rp_rows:
            by_role.setdefault(rid, []).append(str(pcode))
        return [
            RoleSummary(
                id=r.id,
                code=r.code,
                name_vi=r.name_vi,
                name_en=r.name_en,
                description=r.description,
                is_system=r.is_system,
                permissions=sorted(by_role.get(r.id, [])),
            )
            for r in roles
        ]

    @staticmethod
    async def list_users(
        db: AsyncSession,
        *,
        search: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> AdminUserListResponse:
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        base_stmt = select(User).where(User.deleted_at.is_(None))
        count_stmt = select(func.count(User.id)).where(User.deleted_at.is_(None))
        if search and search.strip():
            like = f"%{search.strip()}%"
            cond = or_(User.email.ilike(like), User.full_name.ilike(like))
            base_stmt = base_stmt.where(cond)
            count_stmt = count_stmt.where(cond)

        total = int((await db.scalar(count_stmt)) or 0)
        users = list(
            (
                await db.scalars(
                    base_stmt.order_by(User.created_at.desc())
                    .offset((page - 1) * page_size)
                    .limit(page_size)
                )
            ).all()
        )
        user_ids = [u.id for u in users]

        sub_map: dict[uuid.UUID, str] = {}
        role_map: dict[uuid.UUID, list[str]] = {}
        if user_ids:
            sub_rows = (
                await db.execute(
                    select(Subscription.user_id, Subscription.billing_tier).where(
                        Subscription.user_id.in_(user_ids)
                    )
                )
            ).all()
            sub_map = {uid: str(tier) for uid, tier in sub_rows}

            role_rows = (
                await db.execute(
                    select(RoleAssignment.subject_id, Role.code)
                    .join(Role, Role.id == RoleAssignment.role_id)
                    .where(
                        RoleAssignment.subject_id.in_(user_ids),
                        RoleAssignment.is_active.is_(True),
                    )
                )
            ).all()
            for uid, rcode in role_rows:
                role_map.setdefault(uid, []).append(str(rcode))

        return AdminUserListResponse(
            items=[
                AdminUserListItem(
                    id=u.id,
                    email=u.email,
                    full_name=u.full_name,
                    user_class=u.user_class,
                    is_active=u.is_active,
                    email_verified=u.email_verified,
                    billing_tier=sub_map.get(u.id, "free"),
                    roles=sorted(set(role_map.get(u.id, []))),
                    created_at=u.created_at,
                )
                for u in users
            ],
            total=total,
            page=page,
            page_size=page_size,
        )

    @staticmethod
    async def list_role_assignments(db: AsyncSession) -> list[RoleAssignmentItem]:
        rows = (
            await db.execute(
                select(RoleAssignment, User.email, User.full_name, Role.code)
                .join(User, User.id == RoleAssignment.subject_id)
                .join(Role, Role.id == RoleAssignment.role_id)
                .where(RoleAssignment.is_active.is_(True))
                .order_by(RoleAssignment.created_at.desc())
            )
        ).all()
        return [
            RoleAssignmentItem(
                id=ra.id,
                subject_id=ra.subject_id,
                subject_email=str(email),
                subject_name=str(name),
                role_code=str(rcode),
                scope_type=ra.scope_type,
                scope_id=ra.scope_id,
                is_active=ra.is_active,
                created_at=ra.created_at,
            )
            for ra, email, name, rcode in rows
        ]

    @staticmethod
    async def assign_role(
        db: AsyncSession,
        ctx: AdminContext,
        payload: AssignRoleRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> RoleAssignmentItem:
        # Security Rule: Never allow self-escalation or non-super_admin granting super_admin
        if payload.subject_id == ctx.user.id:
            await record_admin_audit(
                db,
                actor=ctx.user,
                actor_roles=ctx.roles,
                action="rbac.self_escalation_blocked",
                resource_type="role_assignment",
                resource_id=str(payload.subject_id),
                after={"role_code": payload.role_code},
                reason=payload.reason,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            await db.commit()
            raise AppException(
                code="SELF_ROLE_ASSIGNMENT_FORBIDDEN",
                message="Administrators cannot assign or elevate their own roles.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        if payload.role_code == "super_admin" and "super_admin" not in ctx.roles:
            await record_admin_audit(
                db,
                actor=ctx.user,
                actor_roles=ctx.roles,
                action="rbac.super_admin_escalation_blocked",
                resource_type="role_assignment",
                resource_id=str(payload.subject_id),
                after={"role_code": payload.role_code},
                reason=payload.reason,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            await db.commit()
            raise AppException(
                code="SUPER_ADMIN_ONLY",
                message="Only Super Admin may assign the super_admin role.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        target_user = await db.scalar(
            select(User).where(User.id == payload.subject_id, User.deleted_at.is_(None))
        )
        if target_user is None:
            raise AppException(
                code="USER_NOT_FOUND",
                message="Target user was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        role = await db.scalar(select(Role).where(Role.code == payload.role_code))
        if role is None:
            raise AppException(
                code="ROLE_NOT_FOUND",
                message=f"Role '{payload.role_code}' does not exist.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        existing = await db.scalar(
            select(RoleAssignment).where(
                RoleAssignment.subject_id == target_user.id,
                RoleAssignment.role_id == role.id,
                RoleAssignment.scope_type == payload.scope_type.value,
                RoleAssignment.scope_id == payload.scope_id,
                RoleAssignment.is_active.is_(True),
            )
        )
        if existing is not None:
            return RoleAssignmentItem(
                id=existing.id,
                subject_id=target_user.id,
                subject_email=target_user.email,
                subject_name=target_user.full_name,
                role_code=role.code,
                scope_type=existing.scope_type,
                scope_id=existing.scope_id,
                is_active=existing.is_active,
                created_at=existing.created_at,
            )

        now = datetime.now(UTC)
        assignment = RoleAssignment(
            id=uuid.uuid4(),
            subject_id=target_user.id,
            role_id=role.id,
            scope_type=payload.scope_type.value,
            scope_id=payload.scope_id,
            granted_by=ctx.user.id,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        db.add(assignment)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="rbac.role_assigned",
            resource_type="role_assignment",
            resource_id=str(assignment.id),
            scope_type=payload.scope_type.value,
            scope_id=payload.scope_id,
            after={
                "subject_id": str(target_user.id),
                "subject_email": target_user.email,
                "role_code": role.code,
            },
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return RoleAssignmentItem(
            id=assignment.id,
            subject_id=target_user.id,
            subject_email=target_user.email,
            subject_name=target_user.full_name,
            role_code=role.code,
            scope_type=assignment.scope_type,
            scope_id=assignment.scope_id,
            is_active=True,
            created_at=assignment.created_at or now,
        )

    @staticmethod
    async def revoke_role(
        db: AsyncSession,
        ctx: AdminContext,
        assignment_id: uuid.UUID,
        payload: RevokeRoleRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> dict[str, object]:
        assignment = await db.scalar(
            select(RoleAssignment).where(
                RoleAssignment.id == assignment_id,
                RoleAssignment.is_active.is_(True),
            )
        )
        if assignment is None:
            raise AppException(
                code="ROLE_ASSIGNMENT_NOT_FOUND",
                message="Active role assignment was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        assignment.is_active = False
        assignment.revoked_at = datetime.now(UTC)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="rbac.role_revoked",
            resource_type="role_assignment",
            resource_id=str(assignment.id),
            before={"subject_id": str(assignment.subject_id), "is_active": True},
            after={"subject_id": str(assignment.subject_id), "is_active": False},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return {"revoked": True, "assignment_id": str(assignment.id)}

    @staticmethod
    async def list_feature_flags(db: AsyncSession) -> list[FeatureFlagItem]:
        rows = list((await db.scalars(select(FeatureFlag).order_by(FeatureFlag.key))).all())
        return [
            FeatureFlagItem(
                id=f.id,
                key=f.key,
                name_vi=f.name_vi,
                name_en=f.name_en,
                description=f.description,
                is_enabled=f.is_enabled,
                scope_type=f.scope_type,
                version=f.version,
                can_rollback=f.previous_state is not None,
                updated_at=f.updated_at or f.created_at or datetime.now(UTC),
            )
            for f in rows
        ]

    @staticmethod
    async def upsert_feature_flag(
        db: AsyncSession,
        ctx: AdminContext,
        payload: UpsertFeatureFlagRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> FeatureFlagItem:
        now = datetime.now(UTC)
        existing = await db.scalar(select(FeatureFlag).where(FeatureFlag.key == payload.key))
        if existing is None:
            flag = FeatureFlag(
                id=uuid.uuid4(),
                key=payload.key,
                name_vi=payload.name_vi,
                name_en=payload.name_en,
                description=payload.description,
                is_enabled=payload.is_enabled,
                scope_type=payload.scope_type.value,
                version=1,
                updated_by=ctx.user.id,
                created_at=now,
                updated_at=now,
            )
            db.add(flag)
            before_state = None
            action = "feature_flag.created"
        else:
            before_state = {
                "is_enabled": existing.is_enabled,
                "version": existing.version,
                "name_vi": existing.name_vi,
                "name_en": existing.name_en,
            }
            existing.previous_state = before_state
            existing.name_vi = payload.name_vi
            existing.name_en = payload.name_en
            existing.description = payload.description
            existing.is_enabled = payload.is_enabled
            existing.scope_type = payload.scope_type.value
            existing.version += 1
            existing.updated_by = ctx.user.id
            existing.updated_at = now
            flag = existing
            action = "feature_flag.updated"

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action=action,
            resource_type="feature_flag",
            resource_id=flag.key,
            scope_type=flag.scope_type,
            before=before_state,
            after={"is_enabled": flag.is_enabled, "version": flag.version},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return FeatureFlagItem(
            id=flag.id,
            key=flag.key,
            name_vi=flag.name_vi,
            name_en=flag.name_en,
            description=flag.description,
            is_enabled=flag.is_enabled,
            scope_type=flag.scope_type,
            version=flag.version,
            can_rollback=flag.previous_state is not None,
            updated_at=flag.updated_at or now,
        )

    @staticmethod
    async def toggle_feature_flag(
        db: AsyncSession,
        ctx: AdminContext,
        key: str,
        payload: ToggleFeatureFlagRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> FeatureFlagItem:
        flag = await db.scalar(select(FeatureFlag).where(FeatureFlag.key == key))
        if flag is None:
            raise AppException(
                code="FEATURE_FLAG_NOT_FOUND",
                message=f"Feature flag '{key}' was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        now = datetime.now(UTC)
        before_state = {"is_enabled": flag.is_enabled, "version": flag.version}
        flag.previous_state = before_state
        flag.is_enabled = payload.is_enabled
        flag.version += 1
        flag.updated_by = ctx.user.id
        flag.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="feature_flag.toggled",
            resource_type="feature_flag",
            resource_id=flag.key,
            scope_type=flag.scope_type,
            before=before_state,
            after={"is_enabled": flag.is_enabled, "version": flag.version},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return FeatureFlagItem(
            id=flag.id,
            key=flag.key,
            name_vi=flag.name_vi,
            name_en=flag.name_en,
            description=flag.description,
            is_enabled=flag.is_enabled,
            scope_type=flag.scope_type,
            version=flag.version,
            can_rollback=True,
            updated_at=flag.updated_at or now,
        )

    @staticmethod
    async def rollback_feature_flag(
        db: AsyncSession,
        ctx: AdminContext,
        key: str,
        payload: RollbackRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> FeatureFlagItem:
        flag = await db.scalar(select(FeatureFlag).where(FeatureFlag.key == key))
        if flag is None:
            raise AppException(
                code="FEATURE_FLAG_NOT_FOUND",
                message=f"Feature flag '{key}' was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if not flag.previous_state or "is_enabled" not in flag.previous_state:
            raise AppException(
                code="FEATURE_FLAG_NO_ROLLBACK",
                message="No previous state available to rollback this feature flag.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        now = datetime.now(UTC)
        before_state = {"is_enabled": flag.is_enabled, "version": flag.version}
        restored_enabled = bool(flag.previous_state["is_enabled"])
        flag.previous_state = before_state
        flag.is_enabled = restored_enabled
        flag.version += 1
        flag.updated_by = ctx.user.id
        flag.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="feature_flag.rolled_back",
            resource_type="feature_flag",
            resource_id=flag.key,
            scope_type=flag.scope_type,
            before=before_state,
            after={"is_enabled": flag.is_enabled, "version": flag.version},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return FeatureFlagItem(
            id=flag.id,
            key=flag.key,
            name_vi=flag.name_vi,
            name_en=flag.name_en,
            description=flag.description,
            is_enabled=flag.is_enabled,
            scope_type=flag.scope_type,
            version=flag.version,
            can_rollback=True,
            updated_at=flag.updated_at or now,
        )

    @staticmethod
    async def list_configs(
        db: AsyncSession,
        *,
        category: str | None = None,
        active_only: bool = True,
    ) -> list[ConfigVersionItem]:
        stmt = select(ConfigVersion)
        if category:
            stmt = stmt.where(ConfigVersion.category == category)
        if active_only:
            stmt = stmt.where(ConfigVersion.is_active.is_(True))
        rows = list(
            (
                await db.scalars(
                    stmt.order_by(ConfigVersion.config_key, ConfigVersion.version.desc())
                )
            ).all()
        )
        return [
            ConfigVersionItem(
                id=c.id,
                config_key=c.config_key,
                category=c.category,
                version=c.version,
                value_json=dict(c.value_json or {}),
                is_active=c.is_active,
                change_reason=c.change_reason,
                created_at=c.created_at or datetime.now(UTC),
            )
            for c in rows
        ]

    @staticmethod
    async def create_config_version(
        db: AsyncSession,
        ctx: AdminContext,
        payload: CreateConfigVersionRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ConfigVersionItem:
        current = await db.scalar(
            select(ConfigVersion)
            .where(ConfigVersion.config_key == payload.config_key)
            .order_by(ConfigVersion.version.desc())
            .limit(1)
        )
        next_version = (current.version + 1) if current else 1
        before_val = current.value_json if current else None

        if current is not None:
            await db.execute(
                update(ConfigVersion)
                .where(ConfigVersion.config_key == payload.config_key)
                .values(is_active=False)
            )

        now = datetime.now(UTC)
        row = ConfigVersion(
            id=uuid.uuid4(),
            config_key=payload.config_key,
            category=payload.category.value,
            version=next_version,
            value_json=payload.value_json,
            is_active=True,
            change_reason=payload.change_reason,
            created_by=ctx.user.id,
            created_at=now,
        )
        db.add(row)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="config.version_created",
            resource_type="config_version",
            resource_id=f"{payload.config_key}@v{next_version}",
            before={"version": current.version, "value": before_val} if current else None,
            after={"version": next_version, "value": payload.value_json},
            reason=payload.change_reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return ConfigVersionItem(
            id=row.id,
            config_key=row.config_key,
            category=row.category,
            version=row.version,
            value_json=dict(row.value_json),
            is_active=True,
            change_reason=row.change_reason,
            created_at=row.created_at or now,
        )

    @staticmethod
    async def rollback_config_version(
        db: AsyncSession,
        ctx: AdminContext,
        config_key: str,
        target_version: int,
        payload: RollbackRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ConfigVersionItem:
        target = await db.scalar(
            select(ConfigVersion).where(
                ConfigVersion.config_key == config_key,
                ConfigVersion.version == target_version,
            )
        )
        if target is None:
            raise AppException(
                code="CONFIG_VERSION_NOT_FOUND",
                message=f"Config '{config_key}' version {target_version} was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        latest = await db.scalar(
            select(ConfigVersion)
            .where(ConfigVersion.config_key == config_key)
            .order_by(ConfigVersion.version.desc())
            .limit(1)
        )
        next_version = (latest.version + 1) if latest else 1
        await db.execute(
            update(ConfigVersion)
            .where(ConfigVersion.config_key == config_key)
            .values(is_active=False)
        )
        now = datetime.now(UTC)
        new_row = ConfigVersion(
            id=uuid.uuid4(),
            config_key=config_key,
            category=target.category,
            version=next_version,
            value_json=dict(target.value_json or {}),
            is_active=True,
            change_reason=f"Rollback to v{target_version}: {payload.reason}",
            created_by=ctx.user.id,
            created_at=now,
        )
        db.add(new_row)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="config.rolled_back",
            resource_type="config_version",
            resource_id=f"{config_key}@v{next_version}",
            before={"version": latest.version, "value": latest.value_json} if latest else None,
            after={
                "version": next_version,
                "restored_from": target_version,
                "value": target.value_json,
            },
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return ConfigVersionItem(
            id=new_row.id,
            config_key=new_row.config_key,
            category=new_row.category,
            version=new_row.version,
            value_json=dict(new_row.value_json),
            is_active=True,
            change_reason=new_row.change_reason,
            created_at=new_row.created_at or now,
        )

    @staticmethod
    async def list_audit_events(
        db: AsyncSession,
        *,
        action: str | None = None,
        resource_type: str | None = None,
        page: int = 1,
        page_size: int = 30,
    ) -> AdminAuditListResponse:
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        stmt = select(AdminAuditEvent)
        count_stmt = select(func.count(AdminAuditEvent.id))
        if action:
            stmt = stmt.where(AdminAuditEvent.action.ilike(f"%{action.strip()}%"))
            count_stmt = count_stmt.where(AdminAuditEvent.action.ilike(f"%{action.strip()}%"))
        if resource_type:
            stmt = stmt.where(AdminAuditEvent.resource_type == resource_type.strip())
            count_stmt = count_stmt.where(AdminAuditEvent.resource_type == resource_type.strip())

        total = int((await db.scalar(count_stmt)) or 0)
        rows = list(
            (
                await db.scalars(
                    stmt.order_by(AdminAuditEvent.created_at.desc())
                    .offset((page - 1) * page_size)
                    .limit(page_size)
                )
            ).all()
        )
        return AdminAuditListResponse(
            items=[
                AdminAuditEventItem(
                    id=e.id,
                    actor_id=e.actor_id,
                    actor_email=e.actor_email,
                    actor_roles=[str(r) for r in (e.actor_roles or [])],
                    action=e.action,
                    resource_type=e.resource_type,
                    resource_id=e.resource_id,
                    scope_type=e.scope_type,
                    before_redacted=e.before_redacted,
                    after_redacted=e.after_redacted,
                    reason=e.reason,
                    created_at=e.created_at or datetime.now(UTC),
                )
                for e in rows
            ],
            total=total,
            page=page,
            page_size=page_size,
        )
