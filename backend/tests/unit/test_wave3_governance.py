"""Wave 3 Governance (2-Person Maker-Checker Publication) & Sourced Salary Benchmarks tests."""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext
from app.modules.auth.models import User
from app.modules.career_domain.governance_service import CareerGovernanceService
from app.modules.career_domain.models import CareerDataReview, CareerOccupation
from app.modules.career_domain.schemas import (
    CreateSalaryBenchmarkRequest,
    DecideCareerReviewRequest,
)


def _ctx(user_id: uuid.UUID, email: str) -> AdminContext:
    return AdminContext(
        user=User(id=user_id, email=email, full_name=email, is_active=True),
        roles=frozenset({"product_admin"}),
        permissions=frozenset({"master_data:read", "master_data:write"}),
    )


@pytest.mark.asyncio
async def test_w3_two_person_review_blocks_self_approval_and_allows_peer() -> None:
    """Maker-Checker: submitter cannot self-approve (403); peer reviewer publishes & verifies."""
    now = datetime.now(UTC)
    submitter_id = uuid.uuid4()
    reviewer_id = uuid.uuid4()
    occ = CareerOccupation(
        id=uuid.uuid4(),
        code="registered-nurse",
        name_vi="Điều dưỡng viên",
        name_en="Registered Nurse",
        status="in_review",
        verification_status="pending_review",
        version=1,
        is_regulated=True,
        created_at=now,
        updated_at=now,
    )
    review = CareerDataReview(
        id=uuid.uuid4(),
        entity_type="career_occupation",
        entity_id=occ.id,
        submitter_id=submitter_id,
        status="pending",
        created_at=now,
        updated_at=now,
    )

    # 1. Self-approval MUST fail with 403 SELF_REVIEW_FORBIDDEN
    db_self = MagicMock()
    db_self.scalar = AsyncMock(return_value=review)
    db_self.add = MagicMock()
    db_self.commit = AsyncMock()
    with pytest.raises(AppException) as exc_self:
        await CareerGovernanceService.decide_review(
            db_self,
            _ctx(submitter_id, "maker@careeros.ai"),
            review.id,
            DecideCareerReviewRequest(decision="approved", review_notes="Trying self approve"),
        )
    assert exc_self.value.code == "SELF_REVIEW_FORBIDDEN"
    assert exc_self.value.status_code == 403
    assert occ.status == "in_review"

    # 2. Peer reviewer approves -> occupation becomes published + verified
    db_peer = MagicMock()
    db_peer.scalar = AsyncMock(side_effect=[review, occ])
    db_peer.add = MagicMock()
    db_peer.commit = AsyncMock()
    decided = await CareerGovernanceService.decide_review(
        db_peer,
        _ctx(reviewer_id, "checker@careeros.ai"),
        review.id,
        DecideCareerReviewRequest(decision="approved", review_notes="Verified against MOH source"),
    )
    assert decided.status == "approved"
    assert decided.reviewer_id == reviewer_id
    assert occ.status == "published"
    assert occ.verification_status == "verified"


@pytest.mark.asyncio
async def test_w3_salary_benchmark_enforces_percentiles_and_starts_unverified() -> None:
    """Salary benchmarks require valid p25<=p50<=p75, source_name, and start unverified."""
    db = MagicMock()
    db.add = MagicMock()
    db.commit = AsyncMock()

    with pytest.raises(AppException) as exc_bad:
        await CareerGovernanceService.create_salary_benchmark(
            db,
            _ctx(uuid.uuid4(), "admin@careeros.ai"),
            CreateSalaryBenchmarkRequest(
                occupation_id=uuid.uuid4(),
                job_level_code="mid",
                p25_monthly=20_000_000,
                p50_monthly=15_000_000,
                p75_monthly=25_000_000,
                source_name="VietnamWorks 2026 Report",
                sample_year=2026,
                reason="Invalid percentile test",
            ),
        )
    assert exc_bad.value.code == "INVALID_SALARY_PERCENTILES"

    item = await CareerGovernanceService.create_salary_benchmark(
        db,
        _ctx(uuid.uuid4(), "admin@careeros.ai"),
        CreateSalaryBenchmarkRequest(
            occupation_id=uuid.uuid4(),
            job_level_code="mid",
            p25_monthly=12_000_000,
            p50_monthly=16_000_000,
            p75_monthly=22_000_000,
            source_name="VietnamWorks 2026 Report",
            source_url="https://example.org/salary-2026",
            sample_year=2026,
            reason="Add sourced benchmark draft",
        ),
    )
    assert item.verification_status == "unverified"
    assert item.source_name == "VietnamWorks 2026 Report"
