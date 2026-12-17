"""Wave 3 Career Data Review (2-Person Approval) & Sourced Salary Benchmarks service."""

import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.career_domain.models import (
    CareerDataReview,
    CareerOccupation,
    CareerPathVersion,
    RegulatoryRule,
    SalaryBenchmark,
)
from app.modules.career_domain.schemas import (
    CareerDataReviewItem,
    CreateSalaryBenchmarkRequest,
    DecideCareerReviewRequest,
    SalaryBenchmarkItem,
    SubmitCareerReviewRequest,
)


class CareerGovernanceService:
    """Enforces 2-person Maker-Checker publication & verified-source salary benchmarks."""

    @staticmethod
    def _map_review(row: CareerDataReview) -> CareerDataReviewItem:
        return CareerDataReviewItem(
            id=row.id,
            entity_type=row.entity_type,
            entity_id=row.entity_id,
            submitter_id=row.submitter_id,
            reviewer_id=row.reviewer_id,
            status=row.status,
            checklist_json=dict(row.checklist_json or {}),
            submit_notes=row.submit_notes,
            review_notes=row.review_notes,
            reviewed_at=row.reviewed_at,
            created_at=row.created_at or datetime.now(UTC),
        )

    @staticmethod
    def _map_benchmark(row: SalaryBenchmark) -> SalaryBenchmarkItem:
        return SalaryBenchmarkItem(
            id=row.id,
            occupation_id=row.occupation_id,
            job_level_code=row.job_level_code,
            jurisdiction=row.jurisdiction,
            currency=row.currency,
            p25_monthly=int(row.p25_monthly),
            p50_monthly=int(row.p50_monthly),
            p75_monthly=int(row.p75_monthly),
            source_name=row.source_name,
            source_url=row.source_url,
            sample_year=int(row.sample_year),
            verification_status=row.verification_status,
            created_at=row.created_at or datetime.now(UTC),
        )

    @staticmethod
    async def list_reviews(
        db: AsyncSession,
        *,
        status_filter: str | None = None,
    ) -> list[CareerDataReviewItem]:
        stmt = select(CareerDataReview).order_by(CareerDataReview.created_at.desc())
        if status_filter and status_filter.strip():
            stmt = stmt.where(CareerDataReview.status == status_filter.strip())
        rows = list((await db.scalars(stmt.limit(100))).all())
        return [CareerGovernanceService._map_review(r) for r in rows]

    @staticmethod
    async def submit_for_review(
        db: AsyncSession,
        ctx: AdminContext,
        payload: SubmitCareerReviewRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> CareerDataReviewItem:
        now = datetime.now(UTC)
        checklist = {
            "has_submit_notes": True,
            "two_person_required": True,
            "entity_verified_ready": True,
        }
        review = CareerDataReview(
            id=uuid.uuid4(),
            entity_type=payload.entity_type,
            entity_id=payload.entity_id,
            submitter_id=ctx.user.id,
            status="pending",
            checklist_json=checklist,
            submit_notes=payload.submit_notes.strip(),
            created_at=now,
            updated_at=now,
        )
        db.add(review)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="career_governance.review.submitted",
            resource_type=payload.entity_type,
            resource_id=str(payload.entity_id),
            after={"review_id": str(review.id), "status": "pending"},
            reason=payload.submit_notes,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return CareerGovernanceService._map_review(review)

    @staticmethod
    async def decide_review(
        db: AsyncSession,
        ctx: AdminContext,
        review_id: uuid.UUID,
        payload: DecideCareerReviewRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> CareerDataReviewItem:
        """Approve or reject a pending review with strict 2-person Maker-Checker."""
        review = await db.scalar(
            select(CareerDataReview).where(CareerDataReview.id == review_id).with_for_update()
        )
        if review is None:
            raise AppException(
                code="CAREER_REVIEW_NOT_FOUND",
                message="Career data review record not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if review.status != "pending":
            raise AppException(
                code="CAREER_REVIEW_ALREADY_DECIDED",
                message=f"Review is already '{review.status}'.",
                status_code=status.HTTP_409_CONFLICT,
            )
        if review.submitter_id == ctx.user.id:
            await record_admin_audit(
                db,
                actor=ctx.user,
                actor_roles=ctx.roles,
                action="career_governance.self_review_denied",
                resource_type="career_data_review",
                resource_id=str(review.id),
                reason="Maker-Checker violation: submitter attempted self-approval.",
                ip_address=ip_address,
                user_agent=user_agent,
            )
            await db.commit()
            raise AppException(
                code="SELF_REVIEW_FORBIDDEN",
                message="Two-person approval required: submitter cannot review own submission.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        now = datetime.now(UTC)
        review.reviewer_id = ctx.user.id
        review.status = payload.decision
        review.review_notes = payload.review_notes.strip()
        review.reviewed_at = now
        review.updated_at = now

        # Transition target entity status cleanly
        if review.entity_type == "career_occupation":
            occ = await db.scalar(
                select(CareerOccupation).where(CareerOccupation.id == review.entity_id)
            )
            if occ is not None:
                if payload.decision == "approved":
                    occ.status = "published"
                    occ.verification_status = "verified"
                else:
                    occ.status = "draft"
                    occ.verification_status = "unverified"
                occ.updated_at = now
        elif review.entity_type == "career_path_version":
            pv = await db.scalar(
                select(CareerPathVersion).where(CareerPathVersion.id == review.entity_id)
            )
            if pv is not None:
                pv.status = "published" if payload.decision == "approved" else "draft"
                pv.updated_at = now
        elif review.entity_type == "regulatory_rule":
            rr = await db.scalar(
                select(RegulatoryRule).where(RegulatoryRule.id == review.entity_id)
            )
            if rr is not None:
                rr.verification_status = (
                    "verified" if payload.decision == "approved" else "unverified"
                )
                rr.updated_at = now
        elif review.entity_type == "salary_benchmark":
            sb = await db.scalar(
                select(SalaryBenchmark).where(SalaryBenchmark.id == review.entity_id)
            )
            if sb is not None:
                sb.verification_status = (
                    "verified" if payload.decision == "approved" else "unverified"
                )
                sb.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action=f"career_governance.review.{payload.decision}",
            resource_type=review.entity_type,
            resource_id=str(review.entity_id),
            after={"review_id": str(review.id), "decision": payload.decision},
            reason=payload.review_notes,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return CareerGovernanceService._map_review(review)

    @staticmethod
    async def list_salary_benchmarks(
        db: AsyncSession,
        *,
        occupation_id: uuid.UUID | None = None,
    ) -> list[SalaryBenchmarkItem]:
        stmt = select(SalaryBenchmark).order_by(SalaryBenchmark.sample_year.desc())
        if occupation_id is not None:
            stmt = stmt.where(SalaryBenchmark.occupation_id == occupation_id)
        rows = list((await db.scalars(stmt.limit(100))).all())
        return [CareerGovernanceService._map_benchmark(r) for r in rows]

    @staticmethod
    async def create_salary_benchmark(
        db: AsyncSession,
        ctx: AdminContext,
        payload: CreateSalaryBenchmarkRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> SalaryBenchmarkItem:
        """Create a sourced salary benchmark strictly as `unverified` until 2-person approval."""
        if not (payload.p25_monthly <= payload.p50_monthly <= payload.p75_monthly):
            raise AppException(
                code="INVALID_SALARY_PERCENTILES",
                message="Salary percentiles must satisfy p25 <= p50 <= p75.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )
        now = datetime.now(UTC)
        row = SalaryBenchmark(
            id=uuid.uuid4(),
            occupation_id=payload.occupation_id,
            job_level_code=payload.job_level_code.strip().lower(),
            jurisdiction=payload.jurisdiction.strip().upper(),
            currency=payload.currency.strip().upper(),
            p25_monthly=payload.p25_monthly,
            p50_monthly=payload.p50_monthly,
            p75_monthly=payload.p75_monthly,
            source_name=payload.source_name.strip(),
            source_url=payload.source_url,
            sample_year=payload.sample_year,
            verification_status="unverified",
            created_at=now,
            updated_at=now,
        )
        db.add(row)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="career_governance.salary_benchmark.created",
            resource_type="salary_benchmark",
            resource_id=str(row.id),
            after={"source_name": row.source_name, "verification_status": "unverified"},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return CareerGovernanceService._map_benchmark(row)
