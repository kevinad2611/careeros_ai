import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AdminScopeType(StrEnum):
    PLATFORM = "platform"
    ORGANIZATION = "organization"
    RESOURCE = "resource"


class ConfigCategory(StrEnum):
    AI_QUOTAS = "ai_quotas"
    MODEL_ROUTING = "model_routing"
    PAYMENT = "payment"
    NOTIFICATION = "notification"
    MASTER_DATA = "master_data"


class PermissionItem(BaseModel):
    code: str
    resource: str
    action: str
    scope: str
    description: str | None = None


class RoleSummary(BaseModel):
    id: uuid.UUID
    code: str
    name_vi: str
    name_en: str
    description: str | None = None
    is_system: bool
    permissions: list[str] = Field(default_factory=list)


class AdminMePermissionsResponse(BaseModel):
    user_id: uuid.UUID
    email: str
    full_name: str
    roles: list[str]
    permissions: list[str]


class OperationalAlertItem(BaseModel):
    severity: str  # info | warning | critical
    code: str
    message_vi: str
    message_en: str


class AdminDashboardSummaryResponse(BaseModel):
    total_users: int
    active_users_30d: int
    net_revenue_vnd: int
    pending_payments_count: int
    subscriptions_by_tier: dict[str, int]
    ai_cost_month_usd: float
    ai_requests_month: int
    system_errors_24h: int
    operational_alerts: list[OperationalAlertItem] = Field(default_factory=list)


class AdminUserListItem(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    user_class: str
    is_active: bool
    email_verified: bool
    billing_tier: str
    roles: list[str] = Field(default_factory=list)
    created_at: datetime


class AdminUserListResponse(BaseModel):
    items: list[AdminUserListItem]
    total: int
    page: int
    page_size: int


class RoleAssignmentItem(BaseModel):
    id: uuid.UUID
    subject_id: uuid.UUID
    subject_email: str
    subject_name: str
    role_code: str
    scope_type: str
    scope_id: uuid.UUID | None = None
    is_active: bool
    created_at: datetime


class AssignRoleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject_id: uuid.UUID
    role_code: str = Field(..., min_length=2, max_length=48)
    scope_type: AdminScopeType = AdminScopeType.PLATFORM
    scope_id: uuid.UUID | None = None
    reason: str = Field(..., min_length=5, max_length=500)


class RevokeRoleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str = Field(..., min_length=5, max_length=500)


class FeatureFlagItem(BaseModel):
    id: uuid.UUID
    key: str
    name_vi: str
    name_en: str
    description: str | None = None
    is_enabled: bool
    scope_type: str
    version: int
    can_rollback: bool
    updated_at: datetime


class UpsertFeatureFlagRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str = Field(..., min_length=3, max_length=100, pattern=r"^[a-z0-9][a-z0-9._-]{2,99}$")
    name_vi: str = Field(..., min_length=2, max_length=160)
    name_en: str = Field(..., min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    is_enabled: bool = False
    scope_type: AdminScopeType = AdminScopeType.PLATFORM
    reason: str = Field(..., min_length=5, max_length=500)


class ToggleFeatureFlagRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_enabled: bool
    reason: str = Field(..., min_length=5, max_length=500)


class RollbackRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str = Field(..., min_length=5, max_length=500)


class ConfigVersionItem(BaseModel):
    id: uuid.UUID
    config_key: str
    category: str
    version: int
    value_json: dict[str, Any]
    is_active: bool
    change_reason: str | None = None
    created_at: datetime


class CreateConfigVersionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    config_key: str = Field(
        ..., min_length=3, max_length=100, pattern=r"^[a-z0-9][a-z0-9._-]{2,99}$"
    )
    category: ConfigCategory
    value_json: dict[str, Any]
    change_reason: str = Field(..., min_length=5, max_length=500)


class AdminAuditEventItem(BaseModel):
    id: uuid.UUID
    actor_id: uuid.UUID | None = None
    actor_email: str | None = None
    actor_roles: list[str] = Field(default_factory=list)
    action: str
    resource_type: str
    resource_id: str | None = None
    scope_type: str
    before_redacted: dict[str, Any] | None = None
    after_redacted: dict[str, Any] | None = None
    reason: str | None = None
    created_at: datetime


class AdminAuditListResponse(BaseModel):
    items: list[AdminAuditEventItem]
    total: int
    page: int
    page_size: int


class AIOpsModelBreakdownItem(BaseModel):
    provider: str
    model: str
    requests: int
    tokens: int
    cost_usd: float
    avg_latency_ms: int
    error_rate_pct: float
    fallback_rate_pct: float


class AIOpsFeatureBreakdownItem(BaseModel):
    feature: str
    requests: int
    tokens: int
    cost_usd: float
    cost_per_request_usd: float
    avg_latency_ms: int
    error_rate_pct: float


class AIOpsCostAlertItem(BaseModel):
    level: str  # ok | warning | escalation
    threshold_pct: int
    current_ratio_pct: float
    message_vi: str
    message_en: str
    auto_action_disabled: bool = True


class AIOpsSummaryResponse(BaseModel):
    billing_month: str
    total_requests: int
    succeeded_requests: int
    failed_requests: int
    active_ai_users: int
    total_tokens: int
    total_cost_usd: float
    usd_to_vnd_rate: int
    total_cost_vnd: int
    confirmed_revenue_vnd: int
    cost_to_revenue_pct: float
    cost_per_request_usd: float
    cost_per_user_usd: float
    error_rate_pct: float
    fallback_rate_pct: float
    avg_latency_ms: int
    p95_latency_ms: int
    by_model: list[AIOpsModelBreakdownItem] = Field(default_factory=list)
    by_feature: list[AIOpsFeatureBreakdownItem] = Field(default_factory=list)
    cost_alerts: list[AIOpsCostAlertItem] = Field(default_factory=list)


class RevenuePlanBreakdownItem(BaseModel):
    plan_code: str
    is_recurring_mrr: bool
    paid_orders: int
    refunded_orders: int
    cash_collected_vnd: int
    refund_amount_vnd: int
    recognized_revenue_vnd: int


class RevenueGatewayBreakdownItem(BaseModel):
    gateway_code: str
    paid_orders: int
    pending_orders: int
    failed_or_expired_orders: int
    refunded_orders: int
    cash_collected_vnd: int
    refund_amount_vnd: int


class RevenueAnalyticsResponse(BaseModel):
    billing_month: str
    display_timezone: str = "Asia/Ho_Chi_Minh"
    cash_collected_vnd: int
    recognized_revenue_vnd: int
    mrr_vnd: int
    refund_amount_vnd: int
    pending_amount_vnd: int
    paid_orders_count: int
    pending_orders_count: int
    failed_or_expired_orders_count: int
    refunded_orders_count: int
    payment_success_rate_pct: float
    paid_conversion_pct: float
    subscription_churn_pct: float
    active_paid_users: int
    active_recurring_users: int
    total_active_users: int
    by_plan: list[RevenuePlanBreakdownItem] = Field(default_factory=list)
    by_gateway: list[RevenueGatewayBreakdownItem] = Field(default_factory=list)
