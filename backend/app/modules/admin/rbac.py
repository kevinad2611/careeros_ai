import time
import uuid
from collections.abc import Callable, Coroutine
from dataclasses import dataclass
from typing import Annotated, Any

from fastapi import Depends, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import AppException
from app.core.rate_limit import RateLimiter
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.admin.models import (
    AdminAuditEvent,
    FeatureFlag,
    Permission,
    Role,
    RoleAssignment,
    RolePermission,
)
from app.modules.auth.models import User
from app.modules.auth.service import AuthService

# Canonical 21 granular permissions (resource:action, scope)
SYSTEM_PERMISSIONS: list[tuple[str, str, str, str, str]] = [
    ("admin.dashboard:read", "admin.dashboard", "read", "platform", "View Admin Dashboard KPIs"),
    ("rbac.roles:read", "rbac.roles", "read", "platform", "View RBAC roles and assignments"),
    ("rbac.roles:assign", "rbac.roles", "assign", "platform", "Assign or revoke admin roles"),
    ("users:read", "users", "read", "platform", "View platform user directory"),
    ("users:manage", "users", "manage", "platform", "Activate/suspend platform accounts"),
    ("plans:read", "plans", "read", "platform", "View plan catalog and versions"),
    ("plans:write", "plans", "write", "platform", "Create or edit draft plan versions"),
    ("plans:approve", "plans", "approve", "platform", "Approve submitted plan versions (4-eyes)"),
    ("plans:publish", "plans", "publish", "platform", "Publish or archive approved plan versions"),
    ("payments:read", "payments", "read", "platform", "View orders, attempts and transactions"),
    (
        "payments:reconcile",
        "payments",
        "reconcile",
        "platform",
        "Verify Vietcombank transfers and resolve reconciliation queue",
    ),
    ("payments:refund", "payments", "refund", "platform", "Execute and audit payment refunds"),
    ("feature_flags:read", "feature_flags", "read", "platform", "View runtime feature flags"),
    (
        "feature_flags:write",
        "feature_flags",
        "write",
        "platform",
        "Toggle, create or rollback feature flags",
    ),
    ("configs:read", "configs", "read", "platform", "View dynamic configuration versions"),
    (
        "configs:write",
        "configs",
        "write",
        "platform",
        "Create or rollback dynamic configuration versions",
    ),
    ("ai_governance:read", "ai_governance", "read", "platform", "View AI cost, routing and quotas"),
    (
        "ai_governance:write",
        "ai_governance",
        "write",
        "platform",
        "Modify AI routing, quotas and budgets",
    ),
    ("audit_logs:read", "audit_logs", "read", "platform", "Read append-only admin audit events"),
    ("master_data:read", "master_data", "read", "platform", "View career taxonomy and master data"),
    ("master_data:write", "master_data", "write", "platform", "Manage taxonomy aliases/visibility"),
]

# Canonical 6 Enterprise Control Panel roles (least-privilege)
SYSTEM_ROLES: list[tuple[str, str, str, str, list[str]]] = [
    (
        "super_admin",
        "Quản trị tối cao (Super Admin)",
        "Super Admin",
        "Full platform governance across RBAC, billing, AI and security.",
        [p[0] for p in SYSTEM_PERMISSIONS],
    ),
    (
        "platform_operator",
        "Vận hành nền tảng (Platform Operator)",
        "Platform Operator",
        "Monitors system health, users and runtime feature flags/kill switches.",
        [
            "admin.dashboard:read",
            "users:read",
            "feature_flags:read",
            "feature_flags:write",
            "configs:read",
            "audit_logs:read",
        ],
    ),
    (
        "finance_admin",
        "Quản trị tài chính (Finance Admin)",
        "Finance Admin",
        "Manages Vietcombank reconciliation, payment verification and refunds.",
        [
            "admin.dashboard:read",
            "plans:read",
            "payments:read",
            "payments:reconcile",
            "payments:refund",
            "audit_logs:read",
        ],
    ),
    (
        "product_admin",
        "Quản trị sản phẩm (Product Admin)",
        "Product Admin",
        "Manages plan catalog drafts, approvals, feature rollouts and master data.",
        [
            "admin.dashboard:read",
            "plans:read",
            "plans:write",
            "plans:approve",
            "plans:publish",
            "feature_flags:read",
            "master_data:read",
            "master_data:write",
        ],
    ),
    (
        "ai_admin",
        "Quản trị AI (AI Admin)",
        "AI Admin",
        "Manages AI model routing, quotas, fallback policies and AI cost governance.",
        [
            "admin.dashboard:read",
            "ai_governance:read",
            "ai_governance:write",
            "configs:read",
            "configs:write",
            "feature_flags:read",
        ],
    ),
    (
        "security_auditor",
        "Kiểm toán bảo mật (Security Auditor)",
        "Security Auditor",
        "Read-only visibility into RBAC assignments, configs and append-only audit logs.",
        [
            "admin.dashboard:read",
            "rbac.roles:read",
            "users:read",
            "feature_flags:read",
            "configs:read",
            "audit_logs:read",
        ],
    ),
]

# Default feature flags per CR-CP-001 & CR-CP-002 (non-P0 payment gateways OFF by default)
DEFAULT_FEATURE_FLAGS: list[tuple[str, str, str, str, bool]] = [
    (
        "payment.gateway.payos",
        "Thanh toán VietQR Tự động qua payOS (Primary)",
        "payOS Automated VietQR Gateway (Primary)",
        "Cổng thanh toán chính: tạo link VietQR & xác nhận tự động qua Webhook HMAC-SHA256.",
        True,
    ),
    (
        "payment.gateway.sepay",
        "Thanh toán VietQR Tự động qua SePay",
        "SePay Automated VietQR Gateway",
        "Cổng VietQR tự động dự phòng (0đ phí duy trì gói Basic), xác thực Apikey Webhook.",
        False,
    ),
    (
        "payment.gateway.vietcombank",
        "Thanh toán Chuyển khoản Vietcombank (Thủ công)",
        "Vietcombank Bank Transfer (Manual Fallback)",
        "Phương thức dự phòng đối soát sao kê 2 bước, không tự duyệt từ ảnh biên lai.",
        True,
    ),
    (
        "payment.gateway.vnpay",
        "Cổng thanh toán VNPay",
        "VNPay Payment Gateway",
        "Tắt mặc định theo CR-CP-002; chỉ bật sau merchant onboarding, sandbox & duyệt Production.",
        False,
    ),
    (
        "payment.gateway.momo",
        "Cổng thanh toán Ví MoMo",
        "MoMo Payment Gateway",
        "Tắt mặc định theo CR-CP-002; chỉ bật sau merchant onboarding, sandbox & duyệt Production.",
        False,
    ),
    (
        "payment.gateway.zalopay",
        "Cổng thanh toán ZaloPay",
        "ZaloPay Payment Gateway",
        "Tắt mặc định; chỉ bật sau hợp đồng, sandbox, kiểm tra chữ ký & duyệt Production.",
        False,
    ),
    (
        "payment.gateway.viettel_money",
        "Cổng thanh toán Viettel Money",
        "Viettel Money Payment Gateway",
        "Tắt mặc định; chỉ bật sau hợp đồng, sandbox, kiểm tra chữ ký & duyệt Production.",
        False,
    ),
    (
        "bilingual.async_translation",
        "Động cơ dịch nội dung động VI → EN bất đồng bộ",
        "Async VI → EN Content Translation Engine",
        "Kích hoạt translation_jobs & localized_content theo phiên bản nội dung nguồn.",
        False,
    ),
    (
        "admin.plan_catalog_v2",
        "Quản lý Danh mục Gói & Phiên bản giá v2",
        "Dynamic Plan Catalog & Versioning v2",
        "Bật đọc quyền lợi & giá từ bảng plan_versions/plan_entitlements.",
        False,
    ),
]

_SENSITIVE_KEYS = (
    "password",
    "secret",
    "token",
    "api_key",
    "apikey",
    "authorization",
    "account_number",
    "cvv",
    "pan",
    "private_key",
)


def redact_sensitive_fields(payload: dict[str, Any] | None) -> dict[str, Any] | None:
    """Recursively mask sensitive keys before persisting to append-only admin_audit_events."""
    if payload is None:
        return None
    sanitized: dict[str, Any] = {}
    for key, val in payload.items():
        lowered = key.lower()
        if any(marker in lowered for marker in _SENSITIVE_KEYS):
            sanitized[key] = "***REDACTED***"
        elif isinstance(val, dict):
            sanitized[key] = redact_sensitive_fields(val)
        elif isinstance(val, list):
            sanitized[key] = [
                redact_sensitive_fields(item) if isinstance(item, dict) else item for item in val
            ]
        else:
            sanitized[key] = val
    return sanitized


@dataclass(frozen=True)
class AdminContext:
    user: User
    roles: frozenset[str]
    permissions: frozenset[str]
    scope_type: str = "platform"

    def has_permission(self, permission_code: str) -> bool:
        return permission_code in self.permissions


async def ensure_rbac_seeded(db: AsyncSession) -> None:
    """Idempotently seed canonical 6 roles, 21 permissions, mappings, and default feature flags."""
    existing_perms = {p.code: p for p in (await db.scalars(select(Permission))).all()}
    for code, resource, action, scope, desc in SYSTEM_PERMISSIONS:
        if code not in existing_perms:
            perm = Permission(
                id=uuid.uuid4(),
                code=code,
                resource=resource,
                action=action,
                scope=scope,
                description=desc,
            )
            db.add(perm)
            existing_perms[code] = perm
    await db.flush()

    existing_roles = {r.code: r for r in (await db.scalars(select(Role))).all()}
    for code, name_vi, name_en, desc, perm_codes in SYSTEM_ROLES:
        role = existing_roles.get(code)
        if role is None:
            role = Role(
                id=uuid.uuid4(),
                code=code,
                name_vi=name_vi,
                name_en=name_en,
                description=desc,
                is_system=True,
            )
            db.add(role)
            await db.flush()
            existing_roles[code] = role

        current_perm_ids = set(
            (
                await db.scalars(
                    select(RolePermission.permission_id).where(RolePermission.role_id == role.id)
                )
            ).all()
        )
        for pcode in perm_codes:
            perm = existing_perms.get(pcode)
            if perm is not None and perm.id not in current_perm_ids:
                db.add(RolePermission(id=uuid.uuid4(), role_id=role.id, permission_id=perm.id))

    existing_flags = {f.key for f in (await db.scalars(select(FeatureFlag))).all()}
    for key, name_vi, name_en, desc, enabled in DEFAULT_FEATURE_FLAGS:
        if key not in existing_flags:
            db.add(
                FeatureFlag(
                    id=uuid.uuid4(),
                    key=key,
                    name_vi=name_vi,
                    name_en=name_en,
                    description=desc,
                    is_enabled=enabled,
                    scope_type="platform",
                    version=1,
                )
            )
    await db.flush()


async def resolve_admin_context(
    db: AsyncSession,
    user: User,
    *,
    scope_type: str = "platform",
) -> AdminContext:
    """Resolve active roles and permissions for user (strictly deny-by-default)."""
    rows = (
        await db.execute(
            select(Role.code, Permission.code)
            .join(RoleAssignment, RoleAssignment.role_id == Role.id)
            .outerjoin(RolePermission, RolePermission.role_id == Role.id)
            .outerjoin(Permission, Permission.id == RolePermission.permission_id)
            .where(
                RoleAssignment.subject_id == user.id,
                RoleAssignment.is_active.is_(True),
                RoleAssignment.scope_type == scope_type,
            )
        )
    ).all()

    roles: set[str] = set()
    perms: set[str] = set()
    for role_code, perm_code in rows:
        if role_code:
            roles.add(str(role_code))
        if perm_code:
            perms.add(str(perm_code))

    return AdminContext(
        user=user,
        roles=frozenset(roles),
        permissions=frozenset(perms),
        scope_type=scope_type,
    )


async def record_admin_audit(
    db: AsyncSession,
    *,
    actor: User | None,
    actor_roles: list[str] | frozenset[str],
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    scope_type: str = "platform",
    scope_id: uuid.UUID | None = None,
    before: dict[str, Any] | None = None,
    after: dict[str, Any] | None = None,
    reason: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> AdminAuditEvent:
    """Append an immutable, redacted administrative audit event."""
    event = AdminAuditEvent(
        id=uuid.uuid4(),
        actor_id=actor.id if actor else None,
        actor_email=actor.email if actor else None,
        actor_roles=sorted(actor_roles),
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        scope_type=scope_type,
        scope_id=scope_id,
        before_redacted=redact_sensitive_fields(before),
        after_redacted=redact_sensitive_fields(after),
        reason=reason,
        ip_address=ip_address,
        user_agent=user_agent[:300] if user_agent else None,
    )
    db.add(event)
    return event


# High-privilege permissions requiring verified Supabase Step-Up MFA (AAL2)
MFA_PROTECTED_PERMISSIONS: frozenset[str] = frozenset(
    {
        "plans:publish",
        "payments:refund",
        "rbac.roles:assign",
    }
)


def require_permission(
    permission_code: str,
    *,
    scope_type: str = "platform",
    require_mfa: bool | None = None,
) -> Callable[..., Coroutine[Any, Any, AdminContext]]:
    """FastAPI dependency enforcing deny-by-default RBAC, admin rate limit & Step-Up MFA."""
    limiter = RateLimiter()

    async def _dependency(
        request: Request,
        current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
        db: Annotated[AsyncSession, Depends(get_db)],
    ) -> AdminContext:
        settings = get_settings()
        await limiter.check_limit(
            key=f"admin:{current_user.user_id}",
            max_requests=settings.rate_limit_admin_per_minute,
            window_seconds=60,
        )

        user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
        ctx = await resolve_admin_context(db, user, scope_type=scope_type)
        if not ctx.has_permission(permission_code):
            await record_admin_audit(
                db,
                actor=user,
                actor_roles=ctx.roles,
                action="rbac.access_denied",
                resource_type="permission",
                resource_id=permission_code,
                scope_type=scope_type,
                reason=(
                    f"Missing permission '{permission_code}' "
                    f"for {request.method} {request.url.path}"
                ),
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
            )
            await db.commit()
            raise AppException(
                code="ADMIN_FORBIDDEN",
                message="You do not have permission to perform this administrative action.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        enforce_mfa = (
            require_mfa
            if require_mfa is not None
            else (settings.admin_mfa_required and permission_code in MFA_PROTECTED_PERMISSIONS)
        )
        if enforce_mfa:
            now_ts = int(time.time())
            mfa_fresh = (
                current_user.mfa_verified_at is not None
                and (now_ts - current_user.mfa_verified_at) <= settings.admin_mfa_max_age_seconds
            )
            if current_user.aal != "aal2" or not mfa_fresh:
                await record_admin_audit(
                    db,
                    actor=user,
                    actor_roles=ctx.roles,
                    action="rbac.mfa_step_up_denied",
                    resource_type="permission",
                    resource_id=permission_code,
                    scope_type=scope_type,
                    reason=(
                        f"Step-Up MFA (AAL2) required or expired (aal={current_user.aal}) "
                        f"for {request.method} {request.url.path}"
                    ),
                    ip_address=request.client.host if request.client else None,
                    user_agent=request.headers.get("user-agent"),
                )
                await db.commit()
                raise AppException(
                    code="MFA_STEP_UP_REQUIRED",
                    message=(
                        "Active Step-Up MFA (AAL2) verification is required for this "
                        "high-privilege administrative action."
                    ),
                    status_code=status.HTTP_403_FORBIDDEN,
                )
        return ctx

    return _dependency
