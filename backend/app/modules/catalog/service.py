import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.models import ApprovalRequest
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.catalog.models import PlanEntitlement, PlanVersion
from app.modules.catalog.schemas import (
    PlanBillingType,
    PlanEntitlementInput,
    PlanEntitlementItem,
    PlanLifecycleActionRequest,
    PlanStatus,
    PlanVersionCreateRequest,
    PlanVersionResponse,
    PlanVersionUpdateRequest,
)

# Canonical 4 current plans (exact approved prices — NEVER silently altered)
DEFAULT_PLAN_CATALOG: list[dict[str, object]] = [
    {
        "plan_code": "free",
        "name_vi": "Gói Miễn phí",
        "name_en": "Free Plan",
        "description_vi": "Trải nghiệm đầy đủ luồng lõi với 5 lượt AI miễn phí mỗi tháng.",
        "description_en": "Explore core AI workflows with 5 free AI credits per month.",
        "billing_type": PlanBillingType.FREE.value,
        "price_vnd": 0,
        "duration_days": None,
        "ai_quota_limit": 5,
        "is_featured": False,
        "entitlements": [
            ("resume_analysis", True, 5, "monthly"),
            ("career_coach", True, 5, "monthly"),
            ("interview_coach", True, 5, "monthly"),
            ("portfolio_generation", True, 1, "lifetime"),
            ("salary_intelligence", False, 0, "none"),
            ("learning_recommendation", False, 0, "none"),
            ("career_analytics", False, 0, "none"),
            ("priority_ai", False, 0, "none"),
            ("bilingual_portfolio", False, 0, "none"),
            ("custom_domain", False, 0, "none"),
            ("linkedin_import", False, 0, "none"),
            ("leadership_voice_interview", False, 0, "none"),
        ],
    },
    {
        "plan_code": "job_hunt_pass",
        "name_vi": "Gói Săn việc Ngắn hạn",
        "name_en": "Job Hunt Pass (14 Days)",
        "description_vi": "Không giới hạn lượt AI 14 ngày cho luồng Săn việc lõi + 1 Portfolio.",
        "description_en": "14-day unlimited core AI tools for active job hunting + 1 Portfolio.",
        "billing_type": PlanBillingType.ONE_TIME.value,
        "price_vnd": 49000,
        "duration_days": 14,
        "ai_quota_limit": None,
        "is_featured": False,
        "entitlements": [
            ("resume_analysis", True, None, "per_order"),
            ("career_coach", True, None, "per_order"),
            ("interview_coach", True, None, "per_order"),
            ("portfolio_generation", True, 1, "per_order"),
            ("salary_intelligence", False, 0, "none"),
            ("learning_recommendation", False, 0, "none"),
            ("career_analytics", False, 0, "none"),
            ("priority_ai", False, 0, "none"),
            ("bilingual_portfolio", False, 0, "none"),
            ("custom_domain", False, 0, "none"),
            ("linkedin_import", False, 0, "none"),
            ("leadership_voice_interview", False, 0, "none"),
        ],
    },
    {
        "plan_code": "monthly_premium",
        "name_vi": "Gói Premium Tháng",
        "name_en": "Monthly Premium",
        "description_vi": (
            "Toàn diện 30 ngày: AI không giới hạn, 2 Portfolio VI/EN, Custom Domain, "
            "LinkedIn Sync, Learning & Salary Intelligence (Junior → Lead)."
        ),
        "description_en": (
            "Complete 30-day growth: unlimited AI, bilingual VI/EN Portfolio, Custom Domain, "
            "LinkedIn Sync, Learning Engine & Salary Intelligence (Junior to Lead)."
        ),
        "billing_type": PlanBillingType.ONE_TIME.value,
        "price_vnd": 99000,
        "duration_days": 30,
        "ai_quota_limit": None,
        "is_featured": True,
        "entitlements": [
            ("resume_analysis", True, None, "monthly"),
            ("career_coach", True, None, "monthly"),
            ("interview_coach", True, None, "monthly"),
            ("portfolio_generation", True, 2, "monthly"),
            ("salary_intelligence", True, None, "monthly"),
            ("learning_recommendation", True, None, "monthly"),
            ("career_analytics", True, None, "monthly"),
            ("priority_ai", True, None, "monthly"),
            ("bilingual_portfolio", True, 2, "monthly"),
            ("custom_domain", True, 1, "monthly"),
            ("linkedin_import", True, None, "monthly"),
            ("leadership_voice_interview", False, 0, "none"),
        ],
    },
    {
        "plan_code": "professional",
        "name_vi": "Gói Professional",
        "name_en": "Professional (Executive)",
        "description_vi": (
            "Dành cho Manager/Director: toàn bộ Premium + Phỏng vấn Leadership & Voice, "
            "Promotion Forecast & Báo cáo Executive Career Analytics."
        ),
        "description_en": (
            "For Managers & Directors: all Premium features + Leadership & Voice Interview, "
            "Promotion Forecast & Executive Career Analytics reports."
        ),
        "billing_type": PlanBillingType.ONE_TIME.value,
        "price_vnd": 299000,
        "duration_days": 30,
        "ai_quota_limit": None,
        "is_featured": False,
        "entitlements": [
            ("resume_analysis", True, None, "monthly"),
            ("career_coach", True, None, "monthly"),
            ("interview_coach", True, None, "monthly"),
            ("portfolio_generation", True, 2, "monthly"),
            ("salary_intelligence", True, None, "monthly"),
            ("learning_recommendation", True, None, "monthly"),
            ("career_analytics", True, None, "monthly"),
            ("priority_ai", True, None, "monthly"),
            ("bilingual_portfolio", True, 2, "monthly"),
            ("custom_domain", True, 1, "monthly"),
            ("linkedin_import", True, None, "monthly"),
            ("leadership_voice_interview", True, None, "monthly"),
        ],
    },
]


class PlanCatalogService:
    """Versioned commercial plan catalog with 4-eyes approval & immutability guarantees."""

    @staticmethod
    async def ensure_default_plans_seeded(db: AsyncSession) -> None:
        now = datetime.now(UTC)
        existing_codes = set((await db.scalars(select(PlanVersion.plan_code))).all())
        for spec in DEFAULT_PLAN_CATALOG:
            code = str(spec["plan_code"])
            if code in existing_codes:
                continue
            pv = PlanVersion(
                id=uuid.uuid4(),
                plan_code=code,
                version_number=1,
                status=PlanStatus.PUBLISHED.value,
                name_vi=str(spec["name_vi"]),
                name_en=str(spec["name_en"]),
                description_vi=str(spec["description_vi"]),
                description_en=str(spec["description_en"]),
                billing_type=str(spec["billing_type"]),
                price_vnd=int(spec["price_vnd"]),  # type: ignore[call-overload]
                currency="VND",
                duration_days=spec["duration_days"],  # type: ignore[arg-type]
                ai_quota_limit=spec["ai_quota_limit"],  # type: ignore[arg-type]
                is_featured=bool(spec["is_featured"]),
                effective_at=now,
                published_at=now,
                change_reason="Baseline v1 commercial plan seed (approved prices preserved)",
                created_at=now,
                updated_at=now,
            )
            db.add(pv)
            await db.flush()
            for fkey, enabled, limit, period in spec["entitlements"]:  # type: ignore[attr-defined]
                db.add(
                    PlanEntitlement(
                        id=uuid.uuid4(),
                        plan_version_id=pv.id,
                        feature_key=fkey,
                        is_enabled=enabled,
                        quota_limit=limit,
                        quota_period=period,
                        created_at=now,
                        updated_at=now,
                    )
                )
        await db.flush()

    @staticmethod
    async def _load_entitlements_map(
        db: AsyncSession, version_ids: list[uuid.UUID]
    ) -> dict[uuid.UUID, list[PlanEntitlement]]:
        grouped: dict[uuid.UUID, list[PlanEntitlement]] = {vid: [] for vid in version_ids}
        if not version_ids:
            return grouped
        rows = (
            await db.scalars(
                select(PlanEntitlement)
                .where(PlanEntitlement.plan_version_id.in_(version_ids))
                .order_by(PlanEntitlement.feature_key)
            )
        ).all()
        for row in rows:
            grouped.setdefault(row.plan_version_id, []).append(row)
        return grouped

    @staticmethod
    def _map_version(pv: PlanVersion, entitlements: list[PlanEntitlement]) -> PlanVersionResponse:
        now = datetime.now(UTC)
        return PlanVersionResponse(
            id=pv.id,
            plan_code=pv.plan_code,
            version_number=pv.version_number,
            status=pv.status,
            name_vi=pv.name_vi,
            name_en=pv.name_en,
            description_vi=pv.description_vi,
            description_en=pv.description_en,
            billing_type=pv.billing_type,
            price_vnd=pv.price_vnd,
            currency=pv.currency,
            duration_days=pv.duration_days,
            ai_quota_limit=pv.ai_quota_limit,
            is_featured=bool(pv.is_featured),
            effective_at=pv.effective_at,
            created_by=pv.created_by,
            submitted_by=pv.submitted_by,
            approved_by=pv.approved_by,
            approved_at=pv.approved_at,
            published_at=pv.published_at,
            archived_at=pv.archived_at,
            change_reason=pv.change_reason,
            entitlements=[
                PlanEntitlementItem(
                    id=e.id,
                    feature_key=e.feature_key,
                    is_enabled=e.is_enabled,
                    quota_limit=e.quota_limit,
                    quota_period=e.quota_period,
                )
                for e in entitlements
            ],
            created_at=pv.created_at or now,
            updated_at=pv.updated_at or now,
        )

    @classmethod
    async def list_plan_versions(
        cls,
        db: AsyncSession,
        *,
        plan_code: str | None = None,
        status_filter: str | None = None,
    ) -> list[PlanVersionResponse]:
        stmt = select(PlanVersion)
        if plan_code:
            stmt = stmt.where(PlanVersion.plan_code == plan_code.strip())
        if status_filter:
            stmt = stmt.where(PlanVersion.status == status_filter.strip())
        rows = list(
            (
                await db.scalars(
                    stmt.order_by(PlanVersion.price_vnd.asc(), PlanVersion.version_number.desc())
                )
            ).all()
        )
        ent_map = await cls._load_entitlements_map(db, [r.id for r in rows])
        return [cls._map_version(r, ent_map.get(r.id, [])) for r in rows]

    @classmethod
    async def list_public_published_plans(cls, db: AsyncSession) -> list[PlanVersionResponse]:
        return await cls.list_plan_versions(db, status_filter=PlanStatus.PUBLISHED.value)

    @classmethod
    async def create_draft_version(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        payload: PlanVersionCreateRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> PlanVersionResponse:
        max_ver = await db.scalar(
            select(func.max(PlanVersion.version_number)).where(
                PlanVersion.plan_code == payload.plan_code
            )
        )
        next_ver = int(max_ver or 0) + 1
        now = datetime.now(UTC)

        pv = PlanVersion(
            id=uuid.uuid4(),
            plan_code=payload.plan_code,
            version_number=next_ver,
            status=PlanStatus.DRAFT.value,
            name_vi=payload.name_vi,
            name_en=payload.name_en,
            description_vi=payload.description_vi,
            description_en=payload.description_en,
            billing_type=payload.billing_type.value,
            price_vnd=payload.price_vnd,
            currency="VND",
            duration_days=payload.duration_days,
            ai_quota_limit=payload.ai_quota_limit,
            is_featured=payload.is_featured,
            effective_at=payload.effective_at,
            created_by=ctx.user.id,
            change_reason=payload.change_reason,
            created_at=now,
            updated_at=now,
        )
        db.add(pv)
        await db.flush()

        ent_rows = cls._build_entitlement_rows(pv.id, payload.entitlements, now)
        for row in ent_rows:
            db.add(row)

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="plan.draft_created",
            resource_type="plan_version",
            resource_id=f"{pv.plan_code}@v{pv.version_number}",
            after={
                "plan_code": pv.plan_code,
                "version_number": pv.version_number,
                "price_vnd": pv.price_vnd,
                "duration_days": pv.duration_days,
            },
            reason=payload.change_reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return cls._map_version(pv, ent_rows)

    @staticmethod
    def _build_entitlement_rows(
        version_id: uuid.UUID,
        items: list[PlanEntitlementInput],
        now: datetime,
    ) -> list[PlanEntitlement]:
        dedup: dict[str, PlanEntitlementInput] = {item.feature_key: item for item in items}
        return [
            PlanEntitlement(
                id=uuid.uuid4(),
                plan_version_id=version_id,
                feature_key=item.feature_key,
                is_enabled=item.is_enabled,
                quota_limit=item.quota_limit,
                quota_period=item.quota_period,
                created_at=now,
                updated_at=now,
            )
            for item in dedup.values()
        ]

    @classmethod
    async def update_draft_version(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        plan_version_id: uuid.UUID,
        payload: PlanVersionUpdateRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> PlanVersionResponse:
        pv = await db.scalar(select(PlanVersion).where(PlanVersion.id == plan_version_id))
        if pv is None:
            raise AppException(
                code="PLAN_VERSION_NOT_FOUND",
                message="Plan version was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        # CP-T06: Published / Pending / Archived versions are strictly immutable
        if pv.status != PlanStatus.DRAFT.value:
            raise AppException(
                code="PLAN_VERSION_IMMUTABLE",
                message=(
                    f"Cannot edit plan version in status '{pv.status}'. "
                    "Create a new draft version to change pricing or entitlements."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )

        before = {"price_vnd": pv.price_vnd, "duration_days": pv.duration_days}
        for field in (
            "name_vi",
            "name_en",
            "description_vi",
            "description_en",
            "price_vnd",
            "duration_days",
            "ai_quota_limit",
            "is_featured",
            "effective_at",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(pv, field, val)
        if payload.billing_type is not None:
            pv.billing_type = payload.billing_type.value
        pv.change_reason = payload.change_reason
        now = datetime.now(UTC)
        pv.updated_at = now

        if payload.entitlements is not None:
            await db.execute(
                delete(PlanEntitlement).where(PlanEntitlement.plan_version_id == pv.id)
            )
            ent_rows = cls._build_entitlement_rows(pv.id, payload.entitlements, now)
            for row in ent_rows:
                db.add(row)
        else:
            ent_rows = list(
                (
                    await db.scalars(
                        select(PlanEntitlement).where(PlanEntitlement.plan_version_id == pv.id)
                    )
                ).all()
            )

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="plan.draft_updated",
            resource_type="plan_version",
            resource_id=f"{pv.plan_code}@v{pv.version_number}",
            before=before,
            after={"price_vnd": pv.price_vnd, "duration_days": pv.duration_days},
            reason=payload.change_reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return cls._map_version(pv, ent_rows)

    @classmethod
    async def submit_for_approval(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        plan_version_id: uuid.UUID,
        payload: PlanLifecycleActionRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> PlanVersionResponse:
        pv = await db.scalar(select(PlanVersion).where(PlanVersion.id == plan_version_id))
        if pv is None:
            raise AppException(
                code="PLAN_VERSION_NOT_FOUND",
                message="Plan version was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if pv.status != PlanStatus.DRAFT.value:
            raise AppException(
                code="INVALID_PLAN_TRANSITION",
                message=f"Only draft versions can be submitted (current: {pv.status}).",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )
        if pv.billing_type != PlanBillingType.FREE.value and not pv.duration_days:
            raise AppException(
                code="PLAN_DURATION_REQUIRED",
                message="Paid plans must define duration_days before submission.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        now = datetime.now(UTC)
        pv.status = PlanStatus.PENDING_APPROVAL.value
        pv.submitted_by = ctx.user.id
        pv.updated_at = now

        db.add(
            ApprovalRequest(
                id=uuid.uuid4(),
                request_type="plan_publish",
                resource_type="plan_version",
                resource_id=str(pv.id),
                payload={
                    "plan_code": pv.plan_code,
                    "version_number": pv.version_number,
                    "price_vnd": pv.price_vnd,
                },
                status="pending",
                requested_by=ctx.user.id,
                created_at=now,
                updated_at=now,
            )
        )
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="plan.submitted_for_approval",
            resource_type="plan_version",
            resource_id=f"{pv.plan_code}@v{pv.version_number}",
            before={"status": "draft"},
            after={"status": "pending_approval"},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        ent_map = await cls._load_entitlements_map(db, [pv.id])
        return cls._map_version(pv, ent_map.get(pv.id, []))

    @classmethod
    async def approve_plan_version(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        plan_version_id: uuid.UUID,
        payload: PlanLifecycleActionRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> PlanVersionResponse:
        pv = await db.scalar(select(PlanVersion).where(PlanVersion.id == plan_version_id))
        if pv is None:
            raise AppException(
                code="PLAN_VERSION_NOT_FOUND",
                message="Plan version was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if pv.status != PlanStatus.PENDING_APPROVAL.value:
            raise AppException(
                code="INVALID_PLAN_TRANSITION",
                message="Only pending_approval plan versions can be approved.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )
        # CP-T05: Strict 4-eyes principle (approver MUST differ from creator/submitter)
        if ctx.user.id in (pv.created_by, pv.submitted_by):
            await record_admin_audit(
                db,
                actor=ctx.user,
                actor_roles=ctx.roles,
                action="plan.self_approval_blocked",
                resource_type="plan_version",
                resource_id=f"{pv.plan_code}@v{pv.version_number}",
                reason=payload.reason,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            await db.commit()
            raise AppException(
                code="SELF_APPROVAL_FORBIDDEN",
                message="Maker-checker violation: creator/submitter cannot self-approve a plan.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        now = datetime.now(UTC)
        pv.approved_by = ctx.user.id
        pv.approved_at = now
        pv.updated_at = now

        await db.execute(
            update(ApprovalRequest)
            .where(
                ApprovalRequest.resource_type == "plan_version",
                ApprovalRequest.resource_id == str(pv.id),
                ApprovalRequest.status == "pending",
            )
            .values(
                status="approved",
                reviewed_by=ctx.user.id,
                review_note=payload.reason,
                reviewed_at=now,
            )
        )
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="plan.approved",
            resource_type="plan_version",
            resource_id=f"{pv.plan_code}@v{pv.version_number}",
            after={"approved_by": str(ctx.user.id), "price_vnd": pv.price_vnd},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        ent_map = await cls._load_entitlements_map(db, [pv.id])
        return cls._map_version(pv, ent_map.get(pv.id, []))

    @classmethod
    async def publish_plan_version(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        plan_version_id: uuid.UUID,
        payload: PlanLifecycleActionRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> PlanVersionResponse:
        pv = await db.scalar(select(PlanVersion).where(PlanVersion.id == plan_version_id))
        if pv is None:
            raise AppException(
                code="PLAN_VERSION_NOT_FOUND",
                message="Plan version was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if pv.status != PlanStatus.PENDING_APPROVAL.value or pv.approved_by is None:
            raise AppException(
                code="PLAN_NOT_APPROVED",
                message="Plan version must be approved by a second reviewer before publishing.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        now = datetime.now(UTC)
        # Archive previous published version of the same plan_code (preserving history/orders)
        await db.execute(
            update(PlanVersion)
            .where(
                PlanVersion.plan_code == pv.plan_code,
                PlanVersion.status == PlanStatus.PUBLISHED.value,
                PlanVersion.id != pv.id,
            )
            .values(status=PlanStatus.ARCHIVED.value, archived_at=now, updated_at=now)
        )
        pv.status = PlanStatus.PUBLISHED.value
        pv.published_at = now
        pv.effective_at = pv.effective_at or now
        pv.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="plan.published",
            resource_type="plan_version",
            resource_id=f"{pv.plan_code}@v{pv.version_number}",
            before={"status": "pending_approval"},
            after={"status": "published", "price_vnd": pv.price_vnd},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        ent_map = await cls._load_entitlements_map(db, [pv.id])
        return cls._map_version(pv, ent_map.get(pv.id, []))

    @classmethod
    async def archive_plan_version(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        plan_version_id: uuid.UUID,
        payload: PlanLifecycleActionRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> PlanVersionResponse:
        pv = await db.scalar(select(PlanVersion).where(PlanVersion.id == plan_version_id))
        if pv is None:
            raise AppException(
                code="PLAN_VERSION_NOT_FOUND",
                message="Plan version was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        now = datetime.now(UTC)
        prev_status = pv.status
        pv.status = PlanStatus.ARCHIVED.value
        pv.archived_at = now
        pv.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="plan.archived",
            resource_type="plan_version",
            resource_id=f"{pv.plan_code}@v{pv.version_number}",
            before={"status": prev_status},
            after={"status": "archived"},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        ent_map = await cls._load_entitlements_map(db, [pv.id])
        return cls._map_version(pv, ent_map.get(pv.id, []))
