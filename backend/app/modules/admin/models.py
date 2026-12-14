import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAtMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Role(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Platform RBAC role (super_admin, platform_operator, finance_admin, etc.)."""

    __tablename__ = "roles"

    code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    name_vi: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_system: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )


class Permission(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Granular permission code (resource:action + scope)."""

    __tablename__ = "permissions"
    __table_args__ = (
        CheckConstraint(
            "scope IN ('platform', 'organization', 'resource')",
            name="ck_permissions_scope",
        ),
    )

    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    resource: Mapped[str] = mapped_column(String(48), nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    scope: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="platform",
        server_default=text("'platform'"),
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class RolePermission(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Many-to-many mapping between roles and permissions."""

    __tablename__ = "role_permissions"
    __table_args__ = (
        UniqueConstraint("role_id", "permission_id", name="uq_role_permissions_pair"),
        Index("idx_role_permissions_role_id", "role_id"),
    )

    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
    )
    permission_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("permissions.id", ondelete="CASCADE"),
        nullable=False,
    )


class RoleAssignment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Scoped assignment of a Role to a User (deny-by-default unless active row exists)."""

    __tablename__ = "role_assignments"
    __table_args__ = (
        CheckConstraint(
            "scope_type IN ('platform', 'organization', 'resource')",
            name="ck_role_assignments_scope_type",
        ),
        Index("idx_role_assignments_subject_active", "subject_id", "is_active"),
    )

    subject_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
    )
    scope_type: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="platform",
        server_default=text("'platform'"),
    )
    scope_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    granted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AdminAuditEvent(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Append-only administrative audit log with redacted before/after snapshots."""

    __tablename__ = "admin_audit_events"
    __table_args__ = (
        Index("idx_admin_audit_actor_created", "actor_id", "created_at"),
        Index("idx_admin_audit_action_created", "action", "created_at"),
    )

    actor_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    actor_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    actor_roles: Mapped[list[Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(48), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    scope_type: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="platform",
        server_default=text("'platform'"),
    )
    scope_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    before_redacted: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    after_redacted: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(300), nullable=True)


class FeatureFlag(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Versioned runtime feature flag / kill switch with instant rollback."""

    __tablename__ = "feature_flags"
    __table_args__ = (
        CheckConstraint(
            "scope_type IN ('platform', 'organization', 'resource')",
            name="ck_feature_flags_scope_type",
        ),
    )

    key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    name_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    scope_type: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="platform",
        server_default=text("'platform'"),
    )
    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    previous_state: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    updated_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )


class ConfigVersion(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Versioned dynamic configuration (AI quotas, model routing, payment, notifications)."""

    __tablename__ = "config_versions"
    __table_args__ = (
        UniqueConstraint("config_key", "version", name="uq_config_versions_key_ver"),
        Index("idx_config_versions_key_active", "config_key", "is_active"),
        CheckConstraint(
            "category IN ('ai_quotas', 'model_routing', 'payment', 'notification', 'master_data')",
            name="ck_config_versions_category",
        ),
    )

    config_key: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    value_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    change_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )


class ApprovalRequest(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Maker-checker (4-eyes) approval request for high-risk administrative changes."""

    __tablename__ = "approval_requests"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected', 'cancelled')",
            name="ck_approval_requests_status",
        ),
        Index("idx_approval_requests_status_created", "status", "created_at"),
    )

    request_type: Mapped[str] = mapped_column(String(48), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(48), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(120), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    requested_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
