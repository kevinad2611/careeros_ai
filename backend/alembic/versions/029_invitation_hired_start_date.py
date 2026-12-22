"""Phase 12 Stage 7: Hired Start Work Date & Linked Experience Sync on Interview Invitations.

Revision ID: 029_invitation_hired_start_date
Revises: 028_employer_members_rbac
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "029_invitation_hired_start_date"
down_revision: str | None = "028_employer_members_rbac"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "interview_invitations",
        sa.Column("start_work_date", sa.Date(), nullable=True),
    )
    op.add_column(
        "interview_invitations",
        sa.Column("linked_experience_id", postgresql.UUID(as_uuid=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("interview_invitations", "linked_experience_id")
    op.drop_column("interview_invitations", "start_work_date")
