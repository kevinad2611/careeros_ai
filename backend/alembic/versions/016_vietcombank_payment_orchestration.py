"""Vietcombank P0 payment orchestration, webhook inbox & reconciliation tables.

Revision ID: 016_vietcombank_payments
Revises: 015_plan_entitlements_catalog
Create Date: 2026-12-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "016_vietcombank_payments"
down_revision: str | None = "015_plan_entitlements_catalog"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "orders",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("order_code", sa.String(40), nullable=False, unique=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "plan_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("plan_versions.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("plan_code", sa.String(48), nullable=False),
        sa.Column("amount_vnd", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(8), nullable=False, server_default=sa.text("'VND'")),
        sa.Column("gateway_code", sa.String(32), nullable=False),
        sa.Column("payment_reference", sa.String(64), nullable=False, unique=True),
        sa.Column("status", sa.String(24), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'pending', 'paid', 'expired', "
            "'cancelled', 'refunded', 'disputed')",
            name="ck_orders_status",
        ),
        sa.CheckConstraint("amount_vnd >= 0", name="ck_orders_amount_non_negative"),
    )
    op.create_index("idx_orders_user_created", "orders", ["user_id", "created_at"])
    op.create_index("idx_orders_status_expires", "orders", ["status", "expires_at"])

    op.create_table(
        "payment_attempts",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "order_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("orders.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("gateway_code", sa.String(32), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False, unique=True),
        sa.Column("amount_vnd", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("provider_txn_id", sa.String(128), nullable=True),
        sa.Column("qr_payload", sa.Text(), nullable=True),
        sa.Column(
            "bank_snapshot",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column("error_code", sa.String(64), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "status IN ('initiated', 'pending', 'succeeded', 'failed', "
            "'expired', 'refunded', 'disputed')",
            name="ck_payment_attempts_status",
        ),
    )
    op.create_index("idx_payment_attempts_order", "payment_attempts", ["order_id", "created_at"])

    op.create_table(
        "payment_webhook_inbox",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("gateway_code", sa.String(32), nullable=False),
        sa.Column("event_id", sa.String(128), nullable=False, unique=True),
        sa.Column("signature_valid", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column(
            "payload_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "processing_status",
            sa.String(24),
            nullable=False,
            server_default=sa.text("'received'"),
        ),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "received_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "processing_status IN ('received', 'processed', 'ignored', 'failed')",
            name="ck_payment_webhook_inbox_status",
        ),
    )
    op.create_index(
        "idx_payment_webhook_inbox_gateway_received",
        "payment_webhook_inbox",
        ["gateway_code", "received_at"],
    )

    op.create_table(
        "reconciliation_items",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "order_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("orders.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "payment_attempt_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("payment_attempts.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("gateway_code", sa.String(32), nullable=False),
        sa.Column("bank_txn_id", sa.String(128), nullable=True, unique=True),
        sa.Column("expected_amount_vnd", sa.Integer(), nullable=False),
        sa.Column("received_amount_vnd", sa.Integer(), nullable=True),
        sa.Column("expected_reference", sa.String(64), nullable=False),
        sa.Column("received_reference", sa.String(128), nullable=True),
        sa.Column(
            "beneficiary_matched",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column("mismatch_reason", sa.Text(), nullable=True),
        sa.Column("status", sa.String(24), nullable=False, server_default=sa.text("'pending'")),
        sa.Column(
            "submitted_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "resolved_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'matched', 'mismatch', 'approved', 'rejected', 'refunded')",
            name="ck_reconciliation_items_status",
        ),
    )
    op.create_index(
        "idx_reconciliation_items_status_created",
        "reconciliation_items",
        ["status", "created_at"],
    )
    op.create_index("idx_reconciliation_items_order", "reconciliation_items", ["order_id"])


def downgrade() -> None:
    op.drop_index("idx_reconciliation_items_order", table_name="reconciliation_items")
    op.drop_index("idx_reconciliation_items_status_created", table_name="reconciliation_items")
    op.drop_table("reconciliation_items")

    op.drop_index("idx_payment_webhook_inbox_gateway_received", table_name="payment_webhook_inbox")
    op.drop_table("payment_webhook_inbox")

    op.drop_index("idx_payment_attempts_order", table_name="payment_attempts")
    op.drop_table("payment_attempts")

    op.drop_index("idx_orders_status_expires", table_name="orders")
    op.drop_index("idx_orders_user_created", table_name="orders")
    op.drop_table("orders")
