"""Phase 12 Stage 3: Employer Accounts (Anti-Scam KYC) & Consent-Gated Interview Invitations.

Revision ID: 025_employer_portal_invites
Revises: 024_worker_dossier_pii_vault
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "025_employer_portal_invites"
down_revision: str | Sequence[str] | None = "024_worker_dossier_pii_vault"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "employer_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_name", sa.String(length=200), nullable=False),
        sa.Column("tax_code", sa.String(length=32), nullable=False),
        sa.Column(
            "business_type",
            sa.String(length=32),
            server_default=sa.text("'factory'"),
            nullable=False,
        ),
        sa.Column("contact_person", sa.String(length=120), nullable=False),
        sa.Column("contact_phone", sa.String(length=24), nullable=False),
        sa.Column("contact_email", sa.String(length=160), nullable=False),
        sa.Column("province_code", sa.String(length=16), nullable=True),
        sa.Column("ward_code", sa.String(length=24), nullable=True),
        sa.Column("industrial_zone_code", sa.String(length=48), nullable=True),
        sa.Column("street_address", sa.String(length=255), nullable=True),
        sa.Column(
            "kyc_status",
            sa.String(length=24),
            server_default=sa.text("'pending'"),
            nullable=False,
        ),
        sa.Column("kyc_notes", sa.String(length=500), nullable=True),
        sa.Column("verified_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "business_type IN ('factory', 'enterprise', 'workshop', "
            "'logistics_warehouse', 'service_retail')",
            name="ck_employer_accounts_business_type",
        ),
        sa.CheckConstraint(
            "kyc_status IN ('pending', 'verified', 'rejected', 'suspended')",
            name="ck_employer_accounts_kyc_status",
        ),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["verified_by"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["province_code"], ["vn_admin_provinces.code"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["ward_code"], ["vn_admin_wards.code"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(
            ["industrial_zone_code"], ["vn_industrial_zones.code"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("owner_user_id", name="uq_employer_accounts_owner_user_id"),
        sa.UniqueConstraint("tax_code", name="uq_employer_accounts_tax_code"),
    )
    op.create_index(
        "idx_employer_accounts_kyc_province",
        "employer_accounts",
        ["kyc_status", "province_code"],
        unique=False,
    )

    op.create_table(
        "interview_invitations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("employer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("candidate_user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("position_title", sa.String(length=160), nullable=False),
        sa.Column("salary_offer_text", sa.String(length=120), nullable=False),
        sa.Column("shift_info", sa.String(length=160), nullable=True),
        sa.Column("interview_location", sa.String(length=255), nullable=False),
        sa.Column("interview_time_text", sa.String(length=120), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.String(length=24),
            server_default=sa.text("'pending'"),
            nullable=False,
        ),
        sa.Column(
            "contact_shared",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("responded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("candidate_note", sa.String(length=300), nullable=True),
        sa.Column(
            "reported_scam",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'accepted', 'declined', 'interviewed', "
            "'hired', 'rejected', 'revoked')",
            name="ck_interview_invitations_status",
        ),
        sa.ForeignKeyConstraint(["employer_id"], ["employer_accounts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["candidate_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_interview_invitations_employer_status",
        "interview_invitations",
        ["employer_id", "status"],
        unique=False,
    )
    op.create_index(
        "idx_interview_invitations_candidate_status",
        "interview_invitations",
        ["candidate_user_id", "status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_interview_invitations_candidate_status", table_name="interview_invitations")
    op.drop_index("idx_interview_invitations_employer_status", table_name="interview_invitations")
    op.drop_table("interview_invitations")
    op.drop_index("idx_employer_accounts_kyc_province", table_name="employer_accounts")
    op.drop_table("employer_accounts")
