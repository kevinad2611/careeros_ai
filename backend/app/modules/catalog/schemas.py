import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PlanStatus(StrEnum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class PlanBillingType(StrEnum):
    FREE = "free"
    ONE_TIME = "one_time"
    RECURRING = "recurring"


class PlanEntitlementInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature_key: str = Field(
        ..., min_length=2, max_length=64, pattern=r"^[a-z0-9][a-z0-9_.-]{1,63}$"
    )
    is_enabled: bool = False
    quota_limit: int | None = Field(default=None, ge=0)
    quota_period: str | None = Field(default=None, max_length=24)


class PlanEntitlementItem(PlanEntitlementInput):
    id: uuid.UUID


class PlanVersionCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    plan_code: str = Field(..., min_length=2, max_length=48, pattern=r"^[a-z0-9][a-z0-9_-]{1,47}$")
    name_vi: str = Field(..., min_length=2, max_length=120)
    name_en: str = Field(..., min_length=2, max_length=120)
    description_vi: str | None = Field(default=None, max_length=1500)
    description_en: str | None = Field(default=None, max_length=1500)
    billing_type: PlanBillingType = PlanBillingType.ONE_TIME
    price_vnd: int = Field(default=0, ge=0, le=50_000_000)
    duration_days: int | None = Field(default=None, ge=1, le=3650)
    ai_quota_limit: int | None = Field(default=None, ge=0, le=100_000)
    is_featured: bool = False
    effective_at: datetime | None = None
    change_reason: str = Field(..., min_length=5, max_length=500)
    entitlements: list[PlanEntitlementInput] = Field(default_factory=list, max_length=40)

    @model_validator(mode="after")
    def validate_commercial_rules(self) -> "PlanVersionCreateRequest":
        if self.billing_type == PlanBillingType.FREE and self.price_vnd != 0:
            raise ValueError("Free plan must have price_vnd = 0.")
        if self.billing_type != PlanBillingType.FREE and self.duration_days is None:
            raise ValueError("Paid plans must specify duration_days (> 0).")
        return self


class PlanVersionUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name_vi: str | None = Field(default=None, min_length=2, max_length=120)
    name_en: str | None = Field(default=None, min_length=2, max_length=120)
    description_vi: str | None = Field(default=None, max_length=1500)
    description_en: str | None = Field(default=None, max_length=1500)
    billing_type: PlanBillingType | None = None
    price_vnd: int | None = Field(default=None, ge=0, le=50_000_000)
    duration_days: int | None = Field(default=None, ge=1, le=3650)
    ai_quota_limit: int | None = Field(default=None, ge=0, le=100_000)
    is_featured: bool | None = None
    effective_at: datetime | None = None
    change_reason: str = Field(..., min_length=5, max_length=500)
    entitlements: list[PlanEntitlementInput] | None = Field(default=None, max_length=40)


class PlanLifecycleActionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str = Field(..., min_length=5, max_length=500)


class PlanVersionResponse(BaseModel):
    id: uuid.UUID
    plan_code: str
    version_number: int
    status: str
    name_vi: str
    name_en: str
    description_vi: str | None = None
    description_en: str | None = None
    billing_type: str
    price_vnd: int
    currency: str
    duration_days: int | None = None
    ai_quota_limit: int | None = None
    is_featured: bool
    effective_at: datetime | None = None
    created_by: uuid.UUID | None = None
    submitted_by: uuid.UUID | None = None
    approved_by: uuid.UUID | None = None
    approved_at: datetime | None = None
    published_at: datetime | None = None
    archived_at: datetime | None = None
    change_reason: str | None = None
    entitlements: list[PlanEntitlementItem] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
