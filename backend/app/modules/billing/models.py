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
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Order(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Commercial checkout order anchored to an immutable PlanVersion snapshot."""

    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'pending', 'paid', 'expired', "
            "'cancelled', 'refunded', 'disputed')",
            name="ck_orders_status",
        ),
        CheckConstraint("amount_vnd >= 0", name="ck_orders_amount_non_negative"),
        Index("idx_orders_user_created", "user_id", "created_at"),
        Index("idx_orders_status_expires", "status", "expires_at"),
    )

    order_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    plan_version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("plan_versions.id", ondelete="RESTRICT"),
        nullable=False,
    )
    plan_code: Mapped[str] = mapped_column(String(48), nullable=False)
    amount_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
        default="VND",
        server_default=text("'VND'"),
    )
    gateway_code: Mapped[str] = mapped_column(String(32), nullable=False)
    payment_reference: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PaymentAttempt(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Individual payment execution attempt under an Order with idempotency protection."""

    __tablename__ = "payment_attempts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('initiated', 'pending', 'succeeded', 'failed', "
            "'expired', 'refunded', 'disputed')",
            name="ck_payment_attempts_status",
        ),
        Index("idx_payment_attempts_order", "order_id", "created_at"),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
    )
    gateway_code: Mapped[str] = mapped_column(String(32), nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    amount_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    provider_txn_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    qr_payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    bank_snapshot: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)


class PaymentWebhookInbox(UUIDPrimaryKeyMixin, Base):
    """Idempotent inbox for gateway webhooks and bank reconciliation feeds."""

    __tablename__ = "payment_webhook_inbox"
    __table_args__ = (
        CheckConstraint(
            "processing_status IN ('received', 'processed', 'ignored', 'failed')",
            name="ck_payment_webhook_inbox_status",
        ),
        Index("idx_payment_webhook_inbox_gateway_received", "gateway_code", "received_at"),
    )

    gateway_code: Mapped[str] = mapped_column(String(32), nullable=False)
    event_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    signature_valid: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    payload_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    processing_status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="received",
        server_default=text("'received'"),
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class ReconciliationItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Two-step finance reconciliation record for Vietcombank bank transfers (CR-CP-002)."""

    __tablename__ = "reconciliation_items"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'matched', 'mismatch', 'approved', 'rejected', 'refunded')",
            name="ck_reconciliation_items_status",
        ),
        Index("idx_reconciliation_items_status_created", "status", "created_at"),
        Index("idx_reconciliation_items_order", "order_id"),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
    )
    payment_attempt_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("payment_attempts.id", ondelete="SET NULL"),
        nullable=True,
    )
    gateway_code: Mapped[str] = mapped_column(String(32), nullable=False)
    bank_txn_id: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)
    expected_amount_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    received_amount_vnd: Mapped[int | None] = mapped_column(Integer, nullable=True)
    expected_reference: Mapped[str] = mapped_column(String(64), nullable=False)
    received_reference: Mapped[str | None] = mapped_column(String(128), nullable=True)
    beneficiary_matched: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    mismatch_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(24),
        nullable=False,
        default="pending",
        server_default=text("'pending'"),
    )
    submitted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    resolved_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
