import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

GatewayCode = Literal["payos", "sepay", "vietcombank", "vnpay", "momo", "zalopay", "viettel_money"]


class GatewayOptionResponse(BaseModel):
    gateway_code: str
    display_name_vi: str
    display_name_en: str
    enabled: bool
    is_primary: bool
    is_automated: bool = False
    priority_rank: int = 99
    bank_config_ready: bool
    cost_tier_vi: str = ""
    cost_tier_en: str = ""
    settlement_speed_vi: str = ""
    settlement_speed_en: str = ""
    webhook_path: str | None = None
    required_env_keys: list[str] = Field(default_factory=list)
    missing_env_keys: list[str] = Field(default_factory=list)
    environment: str = "development"
    description_vi: str
    description_en: str


class AdminUpdateGatewayRequest(BaseModel):
    enabled: bool
    set_as_primary: bool = False
    reason: str = Field(min_length=5, max_length=500)


class CreateOrderRequest(BaseModel):
    plan_code: str = Field(min_length=2, max_length=48)
    gateway_code: GatewayCode = "payos"
    idempotency_key: str | None = Field(default=None, min_length=8, max_length=128)


class BankTransferInstruction(BaseModel):
    bank_name: str
    bank_bin: str
    account_number: str
    account_name: str
    branch: str
    amount_vnd: int
    payment_reference: str
    qr_image_url: str | None = None
    checkout_url: str | None = None
    payos_order_code: int | None = None
    bank_config_ready: bool
    config_warning_vi: str | None = None
    config_warning_en: str | None = None


class OrderResponse(BaseModel):
    id: uuid.UUID
    order_code: str
    user_id: uuid.UUID
    plan_version_id: uuid.UUID
    plan_code: str
    amount_vnd: int
    currency: str
    gateway_code: str
    payment_reference: str
    status: str
    expires_at: datetime | None = None
    paid_at: datetime | None = None
    created_at: datetime
    bank_instruction: BankTransferInstruction | None = None


class ReconciliationVerifyRequest(BaseModel):
    bank_txn_id: str = Field(min_length=3, max_length=128)
    received_amount_vnd: int = Field(ge=0)
    received_reference: str = Field(min_length=2, max_length=128)
    beneficiary_matched: bool = True
    note: str | None = Field(default=None, max_length=500)


class ReconciliationDecisionRequest(BaseModel):
    note: str | None = Field(default=None, max_length=500)


class RefundOrderRequest(BaseModel):
    reason: str = Field(min_length=5, max_length=500)


class StatementImportRowResult(BaseModel):
    row_number: int
    bank_txn_id: str
    amount_vnd: int
    description: str
    outcome: Literal["matched", "mismatch", "duplicate_skipped", "unmatched", "invalid_skipped"]
    order_code: str | None = None
    reason: str | None = None


class StatementImportSummaryResponse(BaseModel):
    filename: str
    total_rows: int
    matched_count: int
    mismatch_count: int
    duplicate_count: int
    unmatched_count: int
    invalid_count: int
    rows: list[StatementImportRowResult]


class ReconciliationItemResponse(BaseModel):
    id: uuid.UUID
    order_id: uuid.UUID
    order_code: str
    plan_code: str
    order_status: str
    user_email: str | None = None
    payment_attempt_id: uuid.UUID | None = None
    gateway_code: str
    bank_txn_id: str | None = None
    expected_amount_vnd: int
    received_amount_vnd: int | None = None
    expected_reference: str
    received_reference: str | None = None
    beneficiary_matched: bool
    mismatch_reason: str | None = None
    status: str
    submitted_by: uuid.UUID | None = None
    resolved_by: uuid.UUID | None = None
    resolution_note: str | None = None
    resolved_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
