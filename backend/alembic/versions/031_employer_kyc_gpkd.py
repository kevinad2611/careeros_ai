"""Phase 12 Stage 8: 2-Step Employer Onboarding & Automated Business License (GPKD) eKYC.

Revision ID: 031_employer_kyc_gpkd
Revises: 030_invitation_employment_ended
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "031_employer_kyc_gpkd"
down_revision: str | None = "030_invitation_employment_ended"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "employer_accounts",
        "company_name",
        existing_type=sa.String(length=200),
        nullable=True,
    )
    op.alter_column(
        "employer_accounts",
        "tax_code",
        existing_type=sa.String(length=32),
        nullable=True,
    )
    op.add_column(
        "employer_accounts",
        sa.Column("legal_representative", sa.String(length=150), nullable=True),
    )
    op.add_column(
        "employer_accounts",
        sa.Column("business_sector", sa.String(length=200), nullable=True),
    )
    op.add_column(
        "employer_accounts",
        sa.Column("gpkd_file_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "employer_accounts",
        sa.Column("gpkd_object_key", sa.String(length=500), nullable=True),
    )
    op.add_column(
        "employer_accounts",
        sa.Column("kyc_verification_method", sa.String(length=32), nullable=True),
    )
    op.add_column(
        "employer_accounts",
        sa.Column("kyc_ocr_result", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column(
        "employer_accounts",
        sa.Column("kyc_match_report", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.drop_constraint(
        "ck_employer_accounts_kyc_status",
        "employer_accounts",
        type_="check",
    )
    op.create_check_constraint(
        "ck_employer_accounts_kyc_status",
        "employer_accounts",
        "kyc_status IN ('draft', 'pending', 'verified', 'rejected', 'suspended')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_employer_accounts_kyc_status",
        "employer_accounts",
        type_="check",
    )
    op.create_check_constraint(
        "ck_employer_accounts_kyc_status",
        "employer_accounts",
        "kyc_status IN ('pending', 'verified', 'rejected', 'suspended')",
    )
    op.drop_column("employer_accounts", "kyc_match_report")
    op.drop_column("employer_accounts", "kyc_ocr_result")
    op.drop_column("employer_accounts", "kyc_verification_method")
    op.drop_column("employer_accounts", "gpkd_object_key")
    op.drop_column("employer_accounts", "gpkd_file_name")
    op.drop_column("employer_accounts", "business_sector")
    op.drop_column("employer_accounts", "legal_representative")
    op.alter_column(
        "employer_accounts",
        "tax_code",
        existing_type=sa.String(length=32),
        nullable=False,
    )
    op.alter_column(
        "employer_accounts",
        "company_name",
        existing_type=sa.String(length=200),
        nullable=False,
    )
