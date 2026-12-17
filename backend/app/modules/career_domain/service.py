import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.auth.models import User
from app.modules.career_domain.models import (
    CareerOccupation,
    CareerUserPosition,
    JobLevel,
    JobRole,
    OccupationSpecialization,
)
from app.modules.career_domain.schemas import (
    CreateOccupationDraftRequest,
    JobLevelItem,
    JobRoleItem,
    OccupationItem,
    OccupationListResponse,
    UpdateOccupationDraftRequest,
    UpsertUserPositionRequest,
    UserPositionItem,
)
from app.modules.career_domain.seed_data import (
    DEFAULT_JOB_LEVELS,
    DEFAULT_JOB_ROLES,
    DRAFT_OCCUPATION_CONFIGS,
)
from app.modules.profile.models import UserProfile
from app.modules.taxonomy.models import TaxonomyNode


class CareerDomainService:
    """Configuration-driven L4 Occupation, Role/Level, and User Position service (Wave 1)."""

    @staticmethod
    def _to_item(row: CareerOccupation) -> OccupationItem:
        return OccupationItem(
            id=row.id,
            code=row.code,
            name_vi=row.name_vi,
            name_en=row.name_en,
            summary_vi=row.summary_vi,
            summary_en=row.summary_en,
            status=row.status,
            verification_status=row.verification_status,
            version=int(row.version),
            is_regulated=bool(row.is_regulated),
            profile_config_json=dict(row.profile_config_json or {}),
            rubric_config_json=dict(row.rubric_config_json or {}),
            glossary_json=[str(x) for x in (row.glossary_json or [])],
            updated_at=row.updated_at,
        )

    @staticmethod
    async def list_occupations(
        db: AsyncSession,
        *,
        search: str | None = None,
        status_filter: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> OccupationListResponse:
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        try:
            stmt = select(CareerOccupation).where(CareerOccupation.deleted_at.is_(None))
            cnt_stmt = select(func.count(CareerOccupation.id)).where(
                CareerOccupation.deleted_at.is_(None)
            )
            if search and search.strip():
                like = f"%{search.strip()}%"
                cond = or_(
                    CareerOccupation.code.ilike(like),
                    CareerOccupation.name_vi.ilike(like),
                    CareerOccupation.name_en.ilike(like),
                )
                stmt = stmt.where(cond)
                cnt_stmt = cnt_stmt.where(cond)
            if status_filter and status_filter.strip():
                stmt = stmt.where(CareerOccupation.status == status_filter.strip())
                cnt_stmt = cnt_stmt.where(CareerOccupation.status == status_filter.strip())

            total = int((await db.scalar(cnt_stmt)) or 0)
            if total > 0:
                rows = list(
                    (
                        await db.scalars(
                            stmt.order_by(CareerOccupation.name_vi.asc())
                            .offset((page - 1) * page_size)
                            .limit(page_size)
                        )
                    ).all()
                )
                return OccupationListResponse(
                    items=[CareerDomainService._to_item(r) for r in rows],
                    total=total,
                    page=page,
                    page_size=page_size,
                )
        except Exception:
            # Safe fallback before staging migration 019 is applied
            pass

        # Fallback to strictly draft/unverified reference configs
        filtered = DRAFT_OCCUPATION_CONFIGS
        if search and search.strip():
            q = search.strip().lower()
            filtered = [
                c
                for c in filtered
                if q in c["code"].lower() or q in c["name_vi"].lower() or q in c["name_en"].lower()
            ]
        if status_filter and status_filter.strip():
            filtered = [c for c in filtered if c["status"] == status_filter.strip()]
        start = (page - 1) * page_size
        sliced = filtered[start : start + page_size]
        return OccupationListResponse(
            items=[OccupationItem(**c) for c in sliced],
            total=len(filtered),
            page=page,
            page_size=page_size,
        )

    @staticmethod
    async def get_occupation_config(db: AsyncSession, code: str) -> OccupationItem:
        clean_code = code.strip().lower()
        try:
            row = await db.scalar(
                select(CareerOccupation).where(
                    CareerOccupation.code == clean_code,
                    CareerOccupation.deleted_at.is_(None),
                )
            )
            if row is not None:
                return CareerDomainService._to_item(row)
        except Exception:
            pass

        for cfg in DRAFT_OCCUPATION_CONFIGS:
            if cfg["code"] == clean_code:
                return OccupationItem(**cfg)

        raise AppException(
            code="OCCUPATION_NOT_FOUND",
            message=f"Occupation '{clean_code}' not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    @staticmethod
    async def create_occupation_draft(
        db: AsyncSession,
        ctx: AdminContext,
        payload: CreateOccupationDraftRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> OccupationItem:
        existing = await db.scalar(
            select(CareerOccupation).where(CareerOccupation.code == payload.code.strip().lower())
        )
        if existing is not None:
            raise AppException(
                code="OCCUPATION_CODE_EXISTS",
                message=f"Occupation code '{payload.code}' already exists.",
                status_code=status.HTTP_409_CONFLICT,
            )

        # Enforce L4 -> L3 ONLY invariant
        if payload.specialization_node_ids:
            nodes = list(
                (
                    await db.scalars(
                        select(TaxonomyNode).where(
                            TaxonomyNode.id.in_(payload.specialization_node_ids)
                        )
                    )
                ).all()
            )
            if len(nodes) != len(set(payload.specialization_node_ids)):
                raise AppException(
                    code="SPECIALIZATION_NODE_NOT_FOUND",
                    message="One or more specialization_node_ids do not exist.",
                    status_code=status.HTTP_404_NOT_FOUND,
                )
            non_l3 = [n.code for n in nodes if int(n.level) != 3]
            if non_l3:
                raise AppException(
                    code="OCCUPATION_L3_LINK_REQUIRED",
                    message=(
                        f"L4 occupations can only link to L3 specializations; invalid: {non_l3}"
                    ),
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                )

        now = datetime.now(UTC)
        occ = CareerOccupation(
            id=uuid.uuid4(),
            code=payload.code.strip().lower(),
            name_vi=payload.name_vi.strip(),
            name_en=payload.name_en.strip(),
            summary_vi=payload.summary_vi,
            summary_en=payload.summary_en,
            status="draft",
            verification_status="unverified",
            version=1,
            is_regulated=payload.is_regulated,
            profile_config_json=payload.profile_config_json,
            rubric_config_json=payload.rubric_config_json,
            glossary_json=payload.glossary_json,
            created_at=now,
            updated_at=now,
        )
        db.add(occ)
        await db.flush()

        for idx, node_id in enumerate(payload.specialization_node_ids):
            db.add(
                OccupationSpecialization(
                    id=uuid.uuid4(),
                    occupation_id=occ.id,
                    specialization_node_id=node_id,
                    is_primary=(idx == 0),
                    created_at=now,
                )
            )

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="career_domain.occupation.created",
            resource_type="career_occupation",
            resource_id=str(occ.id),
            after={"code": occ.code, "status": occ.status, "version": occ.version},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return CareerDomainService._to_item(occ)

    @staticmethod
    async def update_occupation_draft(
        db: AsyncSession,
        ctx: AdminContext,
        occupation_id: uuid.UUID,
        payload: UpdateOccupationDraftRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> OccupationItem:
        occ = await db.scalar(
            select(CareerOccupation).where(
                CareerOccupation.id == occupation_id,
                CareerOccupation.deleted_at.is_(None),
            )
        )
        if occ is None:
            raise AppException(
                code="OCCUPATION_NOT_FOUND",
                message="Occupation not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if occ.status == "published":
            raise AppException(
                code="PUBLISHED_OCCUPATION_IMMUTABLE",
                message="Published occupations are immutable; clone to a new draft version.",
                status_code=status.HTTP_409_CONFLICT,
            )
        if int(occ.version) != int(payload.version):
            raise AppException(
                code="OCCUPATION_VERSION_CONFLICT",
                message=(
                    f"Version conflict: expected {occ.version}, received {payload.version}. "
                    "Reload before saving."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )

        before = {"name_vi": occ.name_vi, "name_en": occ.name_en, "version": int(occ.version)}
        if payload.name_vi is not None:
            occ.name_vi = payload.name_vi.strip()
        if payload.name_en is not None:
            occ.name_en = payload.name_en.strip()
        if payload.summary_vi is not None:
            occ.summary_vi = payload.summary_vi
        if payload.summary_en is not None:
            occ.summary_en = payload.summary_en
        if payload.is_regulated is not None:
            occ.is_regulated = payload.is_regulated
        if payload.profile_config_json is not None:
            occ.profile_config_json = payload.profile_config_json
        if payload.rubric_config_json is not None:
            occ.rubric_config_json = payload.rubric_config_json
        if payload.glossary_json is not None:
            occ.glossary_json = payload.glossary_json

        occ.version = int(occ.version) + 1
        occ.updated_at = datetime.now(UTC)

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="career_domain.occupation.updated",
            resource_type="career_occupation",
            resource_id=str(occ.id),
            before=before,
            after={"name_vi": occ.name_vi, "name_en": occ.name_en, "version": int(occ.version)},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return CareerDomainService._to_item(occ)

    @staticmethod
    async def list_job_roles(db: AsyncSession) -> list[JobRoleItem]:
        try:
            rows = list((await db.scalars(select(JobRole).order_by(JobRole.code.asc()))).all())
            if rows:
                return [
                    JobRoleItem(
                        id=r.id,
                        code=r.code,
                        name_vi=r.name_vi,
                        name_en=r.name_en,
                        career_track=r.career_track,
                        description_vi=r.description_vi,
                        description_en=r.description_en,
                    )
                    for r in rows
                ]
        except Exception:
            pass
        return [JobRoleItem(**item) for item in DEFAULT_JOB_ROLES]

    @staticmethod
    async def list_job_levels(db: AsyncSession) -> list[JobLevelItem]:
        try:
            rows = list(
                (await db.scalars(select(JobLevel).order_by(JobLevel.rank_order.asc()))).all()
            )
            if rows:
                return [
                    JobLevelItem(
                        id=lvl.id,
                        code=lvl.code,
                        name_vi=lvl.name_vi,
                        name_en=lvl.name_en,
                        rank_order=int(lvl.rank_order),
                        skill_stage=lvl.skill_stage,
                    )
                    for lvl in rows
                ]
        except Exception:
            pass
        return [JobLevelItem(**item) for item in DEFAULT_JOB_LEVELS]

    @staticmethod
    async def upsert_user_position(
        db: AsyncSession,
        user: User,
        payload: UpsertUserPositionRequest,
    ) -> UserPositionItem:
        """Archive prior current position (preserving career switch history) and insert new one."""
        now = datetime.now(UTC)
        await db.execute(
            update(CareerUserPosition)
            .where(
                CareerUserPosition.user_id == user.id,
                CareerUserPosition.is_current.is_(True),
            )
            .values(is_current=False, ended_at=now.date(), updated_at=now)
        )
        pos = CareerUserPosition(
            id=uuid.uuid4(),
            user_id=user.id,
            occupation_id=payload.occupation_id,
            job_role_id=payload.job_role_id,
            job_level_id=payload.job_level_id,
            custom_title=payload.custom_title.strip() if payload.custom_title else None,
            employment_status=payload.employment_status,
            education_status=payload.education_status,
            is_current=True,
            started_at=payload.started_at or now.date(),
            created_at=now,
            updated_at=now,
        )
        db.add(pos)

        profile = await db.scalar(select(UserProfile).where(UserProfile.user_id == user.id))
        if profile is not None:
            if payload.career_goal_intent is not None:
                profile.career_goal_intent = payload.career_goal_intent
            if payload.occupation_id is not None:
                profile.primary_occupation_id = payload.occupation_id
            profile.updated_at = now

        await db.commit()
        return UserPositionItem(
            id=pos.id,
            user_id=pos.user_id,
            occupation_id=pos.occupation_id,
            job_role_id=pos.job_role_id,
            job_level_id=pos.job_level_id,
            custom_title=pos.custom_title,
            employment_status=pos.employment_status,
            education_status=pos.education_status,
            is_current=bool(pos.is_current),
            started_at=pos.started_at,
            ended_at=pos.ended_at,
            created_at=pos.created_at or now,
        )
