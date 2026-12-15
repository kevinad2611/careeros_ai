import csv
import io
import uuid
from datetime import UTC, datetime, timedelta, timezone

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
    AIOpsCostAlertItem,
    AIOpsFeatureBreakdownItem,
    AIOpsModelBreakdownItem,
    AIOpsSummaryResponse,
    AssignRoleRequest,
    ConfigVersionItem,
    CreateConfigVersionRequest,
    FeatureFlagItem,
    OperationalAlertItem,
    RevenueAnalyticsResponse,
    RevenueGatewayBreakdownItem,
    RevenuePlanBreakdownItem,
    RevokeRoleRequest,
    RoleAssignmentItem,
    RoleSummary,
    RollbackRequest,
    ToggleFeatureFlagRequest,
    UpsertFeatureFlagRequest,
)
from app.modules.ai_gateway.models import AIUsageLog
from app.modules.auth.models import User
from app.modules.billing.models import Order
from app.modules.subscription.models import Payment, Subscription

_HCM_TZ = timezone(timedelta(hours=7))
_PLAN_DURATION_DAYS: dict[str, int] = {
    "job_hunt_pass": 14,
    "monthly_premium": 30,
    "professional": 30,
}
_RECURRING_MRR_PRICE_VND: dict[str, int] = {
    "monthly_premium": 99_000,
    "professional": 299_000,
}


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

    @staticmethod
    async def get_ai_ops_summary(
        db: AsyncSession,
        *,
        billing_month: str | None = None,
        usd_to_vnd_rate: int = 25000,
    ) -> AIOpsSummaryResponse:
        """Compute AI FinOps metrics and 20%/25% revenue cost alerts (Phase 10 Group E2/E3).

        Alerts are informational/escalation only: NEVER auto-change prices or cut entitlements.
        """
        month_key = (billing_month or datetime.now(UTC).strftime("%Y-%m")).strip()
        try:
            month_start = datetime.strptime(f"{month_key}-01", "%Y-%m-%d").replace(tzinfo=UTC)
        except ValueError as exc:
            raise AppException(
                code="INVALID_BILLING_MONTH",
                message="billing_month must use YYYY-MM format.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            ) from exc

        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1)

        logs = list(
            (
                await db.scalars(
                    select(AIUsageLog).where(AIUsageLog.billing_month == month_key)
                )
            ).all()
        )
        total_requests = len(logs)
        succeeded_requests = sum(1 for row in logs if row.status == "succeeded")
        failed_requests = sum(1 for row in logs if row.status != "succeeded")
        fallback_requests = sum(1 for row in logs if bool(row.fallback_used))
        active_ai_users = len({row.user_id for row in logs})
        total_tokens = sum(int(row.tokens or 0) for row in logs)
        total_cost_usd = sum(float(row.cost or 0) for row in logs)

        latencies = sorted(int(row.latency_ms or 0) for row in logs)
        avg_latency_ms = int(round(sum(latencies) / total_requests)) if total_requests else 0
        p95_latency_ms = (
            latencies[min(len(latencies) - 1, int(0.95 * (len(latencies) - 1)))]
            if latencies
            else 0
        )

        cost_per_request_usd = (
            round(total_cost_usd / total_requests, 6) if total_requests else 0.0
        )
        cost_per_user_usd = (
            round(total_cost_usd / active_ai_users, 6) if active_ai_users else 0.0
        )
        error_rate_pct = (
            round((failed_requests / total_requests) * 100.0, 2) if total_requests else 0.0
        )
        fallback_rate_pct = (
            round((fallback_requests / total_requests) * 100.0, 2) if total_requests else 0.0
        )

        # Breakdown by (provider, model)
        model_buckets: dict[tuple[str, str], list[AIUsageLog]] = {}
        feature_buckets: dict[str, list[AIUsageLog]] = {}
        for row in logs:
            model_buckets.setdefault((row.provider, row.model), []).append(row)
            feature_buckets.setdefault(row.feature, []).append(row)

        by_model: list[AIOpsModelBreakdownItem] = []
        for (provider, model), bucket in model_buckets.items():
            cnt = len(bucket)
            cost_m = sum(float(r.cost or 0) for r in bucket)
            toks_m = sum(int(r.tokens or 0) for r in bucket)
            fail_m = sum(1 for r in bucket if r.status != "succeeded")
            fb_m = sum(1 for r in bucket if bool(r.fallback_used))
            lat_m = int(round(sum(int(r.latency_ms or 0) for r in bucket) / cnt))
            by_model.append(
                AIOpsModelBreakdownItem(
                    provider=provider,
                    model=model,
                    requests=cnt,
                    tokens=toks_m,
                    cost_usd=round(cost_m, 6),
                    avg_latency_ms=lat_m,
                    error_rate_pct=round((fail_m / cnt) * 100.0, 2),
                    fallback_rate_pct=round((fb_m / cnt) * 100.0, 2),
                )
            )
        by_model.sort(key=lambda item: (-item.cost_usd, -item.requests))

        by_feature: list[AIOpsFeatureBreakdownItem] = []
        for feature, bucket in feature_buckets.items():
            cnt = len(bucket)
            cost_f = sum(float(r.cost or 0) for r in bucket)
            toks_f = sum(int(r.tokens or 0) for r in bucket)
            fail_f = sum(1 for r in bucket if r.status != "succeeded")
            lat_f = int(round(sum(int(r.latency_ms or 0) for r in bucket) / cnt))
            by_feature.append(
                AIOpsFeatureBreakdownItem(
                    feature=feature,
                    requests=cnt,
                    tokens=toks_f,
                    cost_usd=round(cost_f, 6),
                    cost_per_request_usd=round(cost_f / cnt, 6),
                    avg_latency_ms=lat_f,
                    error_rate_pct=round((fail_f / cnt) * 100.0, 2),
                )
            )
        by_feature.sort(key=lambda item: (-item.cost_usd, -item.requests))

        # Confirmed paid revenue in billing month (exclude pending, failed, refunded)
        confirmed_revenue_vnd = int(
            (
                await db.scalar(
                    select(func.coalesce(func.sum(Payment.amount), 0)).where(
                        Payment.status == "succeeded",
                        Payment.created_at >= month_start,
                        Payment.created_at < month_end,
                    )
                )
            )
            or 0
        )
        total_cost_vnd = int(round(total_cost_usd * usd_to_vnd_rate))
        if confirmed_revenue_vnd > 0:
            cost_to_revenue_pct = round((total_cost_vnd / confirmed_revenue_vnd) * 100.0, 2)
        elif total_cost_vnd > 0:
            cost_to_revenue_pct = 100.0
        else:
            cost_to_revenue_pct = 0.0

        cost_alerts: list[AIOpsCostAlertItem] = []
        if cost_to_revenue_pct >= 25.0:
            cost_alerts.append(
                AIOpsCostAlertItem(
                    level="escalation",
                    threshold_pct=25,
                    current_ratio_pct=cost_to_revenue_pct,
                    message_vi=(
                        f"CẢNH BÁO LEO THANG: Chi phí AI đạt {cost_to_revenue_pct:.2f}% doanh thu "
                        "tháng (vượt ngưỡng 25%). Cần AI Admin & Finance rà soát model routing. "
                        "Hệ thống KHÔNG tự động đổi giá hay cắt quyền lợi người dùng."
                    ),
                    message_en=(
                        f"ESCALATION: AI cost reached {cost_to_revenue_pct:.2f}% of monthly "
                        "revenue (>= 25% threshold). AI Admin & Finance review required. "
                        "Prices and user entitlements are NOT auto-modified."
                    ),
                    auto_action_disabled=True,
                )
            )
        elif cost_to_revenue_pct >= 20.0:
            cost_alerts.append(
                AIOpsCostAlertItem(
                    level="warning",
                    threshold_pct=20,
                    current_ratio_pct=cost_to_revenue_pct,
                    message_vi=(
                        f"CẢNH BÁO FINOPS: Chi phí AI đạt {cost_to_revenue_pct:.2f}% doanh thu "
                        "tháng (vượt ngưỡng 20%). Theo dõi mật độ token và tỉ lệ fallback. "
                        "Hệ thống KHÔNG tự động đổi giá hay cắt quyền lợi người dùng."
                    ),
                    message_en=(
                        f"FINOPS WARNING: AI cost reached {cost_to_revenue_pct:.2f}% of monthly "
                        "revenue (>= 20% threshold). Monitor token usage and fallback rate. "
                        "Prices and user entitlements are NOT auto-modified."
                    ),
                    auto_action_disabled=True,
                )
            )
        else:
            cost_alerts.append(
                AIOpsCostAlertItem(
                    level="ok",
                    threshold_pct=20,
                    current_ratio_pct=cost_to_revenue_pct,
                    message_vi=(
                        f"Chi phí AI đang ở mức an toàn ({cost_to_revenue_pct:.2f}% doanh thu, "
                        "dưới ngưỡng cảnh báo 20%)."
                    ),
                    message_en=(
                        f"AI cost ratio is healthy ({cost_to_revenue_pct:.2f}% of revenue, "
                        "below the 20% warning threshold)."
                    ),
                    auto_action_disabled=True,
                )
            )

        return AIOpsSummaryResponse(
            billing_month=month_key,
            total_requests=total_requests,
            succeeded_requests=succeeded_requests,
            failed_requests=failed_requests,
            active_ai_users=active_ai_users,
            total_tokens=total_tokens,
            total_cost_usd=round(total_cost_usd, 6),
            usd_to_vnd_rate=usd_to_vnd_rate,
            total_cost_vnd=total_cost_vnd,
            confirmed_revenue_vnd=confirmed_revenue_vnd,
            cost_to_revenue_pct=cost_to_revenue_pct,
            cost_per_request_usd=cost_per_request_usd,
            cost_per_user_usd=cost_per_user_usd,
            error_rate_pct=error_rate_pct,
            fallback_rate_pct=fallback_rate_pct,
            avg_latency_ms=avg_latency_ms,
            p95_latency_ms=p95_latency_ms,
            by_model=by_model,
            by_feature=by_feature,
            cost_alerts=cost_alerts,
        )

    @staticmethod
    def _month_bounds_hcm_to_utc(billing_month: str | None) -> tuple[str, datetime, datetime]:
        now_hcm = datetime.now(_HCM_TZ)
        month_key = (billing_month or now_hcm.strftime("%Y-%m")).strip()
        try:
            start_hcm = datetime.strptime(f"{month_key}-01", "%Y-%m-%d").replace(tzinfo=_HCM_TZ)
        except ValueError as exc:
            raise AppException(
                code="INVALID_BILLING_MONTH",
                message="billing_month must use YYYY-MM format.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            ) from exc
        if start_hcm.month == 12:
            end_hcm = start_hcm.replace(year=start_hcm.year + 1, month=1)
        else:
            end_hcm = start_hcm.replace(month=start_hcm.month + 1)
        return month_key, start_hcm.astimezone(UTC), end_hcm.astimezone(UTC)

    @staticmethod
    def _prorate_recognized_vnd(
        order: Order,
        month_start_utc: datetime,
        month_end_utc: datetime,
    ) -> int:
        if order.status != "paid":
            return 0
        duration_days = _PLAN_DURATION_DAYS.get(order.plan_code, 30)
        service_start = order.paid_at or order.created_at or month_start_utc
        if service_start.tzinfo is None:
            service_start = service_start.replace(tzinfo=UTC)
        service_end = service_start + timedelta(days=duration_days)
        overlap_start = max(service_start, month_start_utc)
        overlap_end = min(service_end, month_end_utc)
        if overlap_end <= overlap_start:
            return 0
        total_seconds = max(1.0, (service_end - service_start).total_seconds())
        overlap_seconds = (overlap_end - overlap_start).total_seconds()
        return int(round(int(order.amount_vnd) * (overlap_seconds / total_seconds)))

    @staticmethod
    async def get_revenue_analytics(
        db: AsyncSession,
        *,
        billing_month: str | None = None,
    ) -> RevenueAnalyticsResponse:
        """Compute Revenue Analytics with strict accounting separation (Phase 10 Group F).

        Rules:
        - Pending orders are NEVER counted as revenue.
        - Refunded transactions are NEVER counted as net collected revenue.
        - 14-day one-off `job_hunt_pass` is NEVER counted in recurring MRR.
        - Display timezone: Asia/Ho_Chi_Minh; storage: UTC.
        """
        month_key, month_start_utc, month_end_utc = AdminService._month_bounds_hcm_to_utc(
            billing_month
        )
        now_utc = datetime.now(UTC)
        # Fetch orders created in the month OR paid orders from up to 31 days prior for recognition
        recognition_lookback = month_start_utc - timedelta(days=31)
        orders = list(
            (
                await db.scalars(
                    select(Order).where(
                        Order.created_at >= recognition_lookback,
                        Order.created_at < month_end_utc,
                    )
                )
            ).all()
        )

        month_orders: list[Order] = []
        recognized_revenue_vnd = 0
        plan_rec_map: dict[str, int] = {}

        for o in orders:
            created = o.created_at or month_start_utc
            if created.tzinfo is None:
                created = created.replace(tzinfo=UTC)
            in_month = month_start_utc <= created < month_end_utc
            if in_month:
                month_orders.append(o)
            if o.status == "paid":
                rec = AdminService._prorate_recognized_vnd(o, month_start_utc, month_end_utc)
                recognized_revenue_vnd += rec
                if rec > 0:
                    plan_rec_map[o.plan_code] = plan_rec_map.get(o.plan_code, 0) + rec

        cash_collected_vnd = 0
        refund_amount_vnd = 0
        pending_amount_vnd = 0
        paid_orders_count = 0
        pending_orders_count = 0
        failed_or_expired_orders_count = 0
        refunded_orders_count = 0

        plan_buckets: dict[str, dict[str, int]] = {}
        gw_buckets: dict[str, dict[str, int]] = {}

        for o in month_orders:
            pb = plan_buckets.setdefault(
                o.plan_code,
                {"paid": 0, "refunded": 0, "cash": 0, "refund": 0},
            )
            gb = gw_buckets.setdefault(
                o.gateway_code,
                {"paid": 0, "pending": 0, "failed": 0, "refunded": 0, "cash": 0, "refund": 0},
            )
            amt = int(o.amount_vnd or 0)
            if o.status == "paid":
                cash_collected_vnd += amt
                paid_orders_count += 1
                pb["paid"] += 1
                pb["cash"] += amt
                gb["paid"] += 1
                gb["cash"] += amt
            elif o.status == "refunded":
                refund_amount_vnd += amt
                refunded_orders_count += 1
                pb["refunded"] += 1
                pb["refund"] += amt
                gb["refunded"] += 1
                gb["refund"] += amt
            elif o.status in ("pending", "draft"):
                pending_amount_vnd += amt
                pending_orders_count += 1
                gb["pending"] += 1
            else:
                # expired / cancelled / disputed / failed
                failed_or_expired_orders_count += 1
                gb["failed"] += 1

        # Include plans that only had recognized carryover from previous month
        for pcode in plan_rec_map:
            plan_buckets.setdefault(pcode, {"paid": 0, "refunded": 0, "cash": 0, "refund": 0})

        terminal_attempts = paid_orders_count + failed_or_expired_orders_count
        payment_success_rate_pct = (
            round((paid_orders_count / terminal_attempts) * 100.0, 2)
            if terminal_attempts > 0
            else 0.0
        )

        # Subscriptions for MRR, Paid Conversion & Churn
        subs = list((await db.scalars(select(Subscription))).all())
        total_active_users = int(
            (await db.scalar(select(func.count(User.id)).where(User.deleted_at.is_(None)))) or 0
        )

        mrr_vnd = 0
        active_paid_users = 0
        active_recurring_users = 0
        churned_paid_in_month = 0

        for sub in subs:
            exp = sub.expires_at
            if exp is not None and exp.tzinfo is None:
                exp = exp.replace(tzinfo=UTC)
            tier = str(sub.billing_tier or "free")
            is_paid_tier = tier in ("job_hunt_pass", "monthly_premium", "professional")
            is_active_now = (
                sub.status == "active"
                and sub.plan == "premium"
                and (exp is None or exp > now_utc)
            )
            if is_paid_tier and is_active_now:
                active_paid_users += 1
                # STRICT: Only recurring monthly plans count in MRR (exclude 14-day job_hunt_pass)
                if tier in _RECURRING_MRR_PRICE_VND:
                    active_recurring_users += 1
                    mrr_vnd += _RECURRING_MRR_PRICE_VND[tier]
            elif is_paid_tier and (
                (exp is not None and month_start_utc <= exp <= min(month_end_utc, now_utc))
                or (
                    sub.status in ("cancelled", "expired")
                    and sub.updated_at is not None
                    and month_start_utc
                    <= (
                        sub.updated_at.replace(tzinfo=UTC)
                        if sub.updated_at.tzinfo is None
                        else sub.updated_at
                    )
                    < month_end_utc
                )
            ):
                churned_paid_in_month += 1

        paid_conversion_pct = (
            round((active_paid_users / total_active_users) * 100.0, 2)
            if total_active_users > 0
            else 0.0
        )
        churn_base = active_paid_users + churned_paid_in_month
        subscription_churn_pct = (
            round((churned_paid_in_month / churn_base) * 100.0, 2) if churn_base > 0 else 0.0
        )

        by_plan = [
            RevenuePlanBreakdownItem(
                plan_code=pcode,
                is_recurring_mrr=pcode in _RECURRING_MRR_PRICE_VND,
                paid_orders=b["paid"],
                refunded_orders=b["refunded"],
                cash_collected_vnd=b["cash"],
                refund_amount_vnd=b["refund"],
                recognized_revenue_vnd=plan_rec_map.get(pcode, 0),
            )
            for pcode, b in sorted(plan_buckets.items())
        ]
        by_gateway = [
            RevenueGatewayBreakdownItem(
                gateway_code=gw,
                paid_orders=b["paid"],
                pending_orders=b["pending"],
                failed_or_expired_orders=b["failed"],
                refunded_orders=b["refunded"],
                cash_collected_vnd=b["cash"],
                refund_amount_vnd=b["refund"],
            )
            for gw, b in sorted(gw_buckets.items())
        ]

        return RevenueAnalyticsResponse(
            billing_month=month_key,
            display_timezone="Asia/Ho_Chi_Minh",
            cash_collected_vnd=cash_collected_vnd,
            recognized_revenue_vnd=recognized_revenue_vnd,
            mrr_vnd=mrr_vnd,
            refund_amount_vnd=refund_amount_vnd,
            pending_amount_vnd=pending_amount_vnd,
            paid_orders_count=paid_orders_count,
            pending_orders_count=pending_orders_count,
            failed_or_expired_orders_count=failed_or_expired_orders_count,
            refunded_orders_count=refunded_orders_count,
            payment_success_rate_pct=payment_success_rate_pct,
            paid_conversion_pct=paid_conversion_pct,
            subscription_churn_pct=subscription_churn_pct,
            active_paid_users=active_paid_users,
            active_recurring_users=active_recurring_users,
            total_active_users=total_active_users,
            by_plan=by_plan,
            by_gateway=by_gateway,
        )

    @staticmethod
    async def export_revenue_ledger_csv(
        db: AsyncSession,
        *,
        billing_month: str | None = None,
    ) -> tuple[str, str]:
        """Generate UTF-8 BOM CSV Finance Export reconciled with Order ledger (Asia/Ho_Chi_Minh)."""
        month_key, month_start_utc, month_end_utc = AdminService._month_bounds_hcm_to_utc(
            billing_month
        )
        orders = list(
            (
                await db.scalars(
                    select(Order)
                    .where(
                        Order.created_at >= month_start_utc,
                        Order.created_at < month_end_utc,
                    )
                    .order_by(Order.created_at.asc())
                )
            ).all()
        )
        buf = io.StringIO()
        buf.write("\ufeff")  # UTF-8 BOM for Excel Vietnamese compatibility
        writer = csv.writer(buf)
        writer.writerow(
            [
                "order_code",
                "payment_reference",
                "plan_code",
                "gateway_code",
                "status",
                "amount_vnd",
                "currency",
                "counts_as_cash_collected",
                "counts_as_mrr",
                "created_at_hcm",
                "paid_at_hcm",
                "created_at_utc",
                "paid_at_utc",
            ]
        )

        def _fmt(dt: datetime | None, tz: timezone) -> str:
            if dt is None:
                return ""
            aware = dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt
            return aware.astimezone(tz).isoformat()

        for o in orders:
            writer.writerow(
                [
                    o.order_code,
                    o.payment_reference,
                    o.plan_code,
                    o.gateway_code,
                    o.status,
                    int(o.amount_vnd or 0),
                    o.currency,
                    "YES" if o.status == "paid" else "NO",
                    "YES"
                    if (o.status == "paid" and o.plan_code in _RECURRING_MRR_PRICE_VND)
                    else "NO",
                    _fmt(o.created_at, _HCM_TZ),
                    _fmt(o.paid_at, _HCM_TZ),
                    _fmt(o.created_at, UTC),
                    _fmt(o.paid_at, UTC),
                ]
            )
        filename = f"careeros-finance-ledger-{month_key}.csv"
        return filename, buf.getvalue()
