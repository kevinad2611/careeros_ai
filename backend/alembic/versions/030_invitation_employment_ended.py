"""Phase 12 Stage 7B: Add employment_ended status & end_work_date to interview_invitations.

Revision ID: 030_invitation_employment_ended
Revises: 029_invitation_hired_start_date
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "030_invitation_employment_ended"
down_revision: str | None = "029_invitation_hired_start_date"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "interview_invitations",
        sa.Column("end_work_date", sa.Date(), nullable=True),
    )
    op.drop_constraint(
        "ck_interview_invitations_status",
        "interview_invitations",
        type_="check",
    )
    op.create_check_constraint(
        "ck_interview_invitations_status",
        "interview_invitations",
        "status IN ('pending', 'accepted', 'declined', 'interviewed', "
        "'hired', 'employment_ended', 'rejected', 'revoked')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_interview_invitations_status",
        "interview_invitations",
        type_="check",
    )
    op.create_check_constraint(
        "ck_interview_invitations_status",
        "interview_invitations",
        "status IN ('pending', 'accepted', 'declined', 'interviewed', "
        "'hired', 'rejected', 'revoked')",
    )
    op.drop_column("interview_invitations", "end_work_date")
