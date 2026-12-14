import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.profile.models import UserProfile
from app.modules.profile.taxonomy import (
    CAREER_TAXONOMY_TREE,
    derive_legacy_user_class,
    get_taxonomy_tree_payload,
)
from app.modules.taxonomy.models import TaxonomyAlias, TaxonomyNode
from app.modules.taxonomy.schemas import (
    TaxonomyAdminSummaryResponse,
    TaxonomyAliasCreateRequest,
    TaxonomyAliasItem,
    TaxonomyNodeAdminItem,
    TaxonomyNodeCreateRequest,
    TaxonomyNodeUpdateRequest,
)


class TaxonomyMasterService:
    """Master Data CRUD & Safe Versioning for 3-level Career Taxonomy (CR-CP-001/TAX)."""

    @staticmethod
    async def ensure_default_taxonomy_seeded(db: AsyncSession) -> int:
        """Idempotently seed all 77 canonical nodes (4 L1 + 14 L2 + 59 L3) into taxonomy_nodes."""
        existing_codes = set((await db.scalars(select(TaxonomyNode.code))).all())
        now = datetime.now(UTC)
        inserted = 0

        for g_idx, group in enumerate(CAREER_TAXONOMY_TREE):
            if group.code not in existing_codes:
                db.add(
                    TaxonomyNode(
                        id=uuid.uuid4(),
                        code=group.code,
                        level=1,
                        parent_code=None,
                        name_vi=group.name_vi,
                        name_en=group.name_en,
                        legacy_user_class=derive_legacy_user_class(group.code, None, None),
                        sort_order=g_idx,
                        is_active=True,
                        version=1,
                        effective_at=now,
                        created_at=now,
                        updated_at=now,
                    )
                )
                existing_codes.add(group.code)
                inserted += 1
        await db.flush()

        for group in CAREER_TAXONOMY_TREE:
            for s_idx, sector in enumerate(group.sectors):
                if sector.code not in existing_codes:
                    db.add(
                        TaxonomyNode(
                            id=uuid.uuid4(),
                            code=sector.code,
                            level=2,
                            parent_code=group.code,
                            name_vi=sector.name_vi,
                            name_en=sector.name_en,
                            legacy_user_class=derive_legacy_user_class(
                                group.code, sector.code, None
                            ),
                            sort_order=s_idx,
                            is_active=True,
                            version=1,
                            effective_at=now,
                            created_at=now,
                            updated_at=now,
                        )
                    )
                    existing_codes.add(sector.code)
                    inserted += 1
        await db.flush()

        for group in CAREER_TAXONOMY_TREE:
            for sector in group.sectors:
                for sp_idx, spec in enumerate(sector.specializations):
                    if spec.code not in existing_codes:
                        db.add(
                            TaxonomyNode(
                                id=uuid.uuid4(),
                                code=spec.code,
                                level=3,
                                parent_code=sector.code,
                                name_vi=spec.name_vi,
                                name_en=spec.name_en,
                                legacy_user_class=derive_legacy_user_class(
                                    group.code, sector.code, spec.code
                                ),
                                sort_order=sp_idx,
                                is_active=True,
                                version=1,
                                effective_at=now,
                                created_at=now,
                                updated_at=now,
                            )
                        )
                        existing_codes.add(spec.code)
                        inserted += 1
        await db.flush()
        return inserted

    @staticmethod
    async def get_public_tree(db: AsyncSession) -> list[dict[str, Any]]:
        """Return active 3-level taxonomy tree from DB (falls back safely to canonical static)."""
        try:
            nodes = (
                await db.scalars(
                    select(TaxonomyNode)
                    .where(
                        TaxonomyNode.is_active.is_(True),
                        TaxonomyNode.deleted_at.is_(None),
                    )
                    .order_by(
                        TaxonomyNode.level.asc(),
                        TaxonomyNode.sort_order.asc(),
                        TaxonomyNode.code,
                    )
                )
            ).all()
        except Exception:
            return get_taxonomy_tree_payload()
        if not nodes:
            return get_taxonomy_tree_payload()

        aliases = (await db.scalars(select(TaxonomyAlias))).all()
        alias_map: dict[str, list[str]] = {}
        for a in aliases:
            terms = [t for t in (a.old_code, a.alias_vi, a.alias_en) if t]
            alias_map.setdefault(a.canonical_code, []).extend(terms)

        groups = [n for n in nodes if n.level == 1]
        sectors_by_parent: dict[str, list[TaxonomyNode]] = {}
        specs_by_parent: dict[str, list[TaxonomyNode]] = {}
        for n in nodes:
            if n.level == 2 and n.parent_code:
                sectors_by_parent.setdefault(n.parent_code, []).append(n)
            elif n.level == 3 and n.parent_code:
                specs_by_parent.setdefault(n.parent_code, []).append(n)

        payload: list[dict[str, Any]] = []
        for g in groups:
            g_sectors: list[dict[str, Any]] = []
            for s in sectors_by_parent.get(g.code, []):
                s_specs = [
                    {
                        "code": sp.code,
                        "name_vi": sp.name_vi,
                        "name_en": sp.name_en,
                        "description_vi": sp.description_vi,
                        "description_en": sp.description_en,
                        "legacy_user_class": sp.legacy_user_class,
                        "aliases": alias_map.get(sp.code, []),
                    }
                    for sp in specs_by_parent.get(s.code, [])
                ]
                g_sectors.append(
                    {
                        "code": s.code,
                        "name_vi": s.name_vi,
                        "name_en": s.name_en,
                        "description_vi": s.description_vi,
                        "description_en": s.description_en,
                        "legacy_user_class": s.legacy_user_class,
                        "aliases": alias_map.get(s.code, []),
                        "specializations": s_specs,
                    }
                )
            payload.append(
                {
                    "code": g.code,
                    "name_vi": g.name_vi,
                    "name_en": g.name_en,
                    "description_vi": g.description_vi,
                    "description_en": g.description_en,
                    "legacy_user_class": g.legacy_user_class,
                    "aliases": alias_map.get(g.code, []),
                    "sectors": g_sectors,
                }
            )
        return payload

    @staticmethod
    async def _compute_usage_counts(db: AsyncSession) -> dict[str, int]:
        counts: dict[str, int] = {}
        for col in (
            UserProfile.industry_group_code,
            UserProfile.industry_sector_code,
            UserProfile.specialization_code,
        ):
            rows = (
                await db.execute(
                    select(col, func.count(UserProfile.id))
                    .where(col.is_not(None))
                    .group_by(col)
                )
            ).all()
            for code, cnt in rows:
                if code:
                    counts[str(code)] = counts.get(str(code), 0) + int(cnt)
        return counts

    @staticmethod
    async def get_admin_summary(db: AsyncSession) -> TaxonomyAdminSummaryResponse:
        await TaxonomyMasterService.ensure_default_taxonomy_seeded(db)
        await db.commit()

        nodes = (
            await db.scalars(
                select(TaxonomyNode)
                .where(TaxonomyNode.deleted_at.is_(None))
                .order_by(
                    TaxonomyNode.level.asc(),
                    TaxonomyNode.sort_order.asc(),
                    TaxonomyNode.code,
                )
            )
        ).all()
        aliases = (
            await db.scalars(select(TaxonomyAlias).order_by(TaxonomyAlias.created_at.desc()))
        ).all()
        usage = await TaxonomyMasterService._compute_usage_counts(db)

        aliases_by_code: dict[str, list[TaxonomyAliasItem]] = {}
        for a in aliases:
            aliases_by_code.setdefault(a.canonical_code, []).append(
                TaxonomyAliasItem(
                    id=a.id,
                    old_code=a.old_code,
                    canonical_code=a.canonical_code,
                    alias_vi=a.alias_vi,
                    alias_en=a.alias_en,
                    reason=a.reason,
                    effective_at=a.effective_at,
                    created_at=a.created_at,
                )
            )

        items = [
            TaxonomyNodeAdminItem(
                id=n.id,
                code=n.code,
                level=int(n.level),
                parent_code=n.parent_code,
                name_vi=n.name_vi,
                name_en=n.name_en,
                description_vi=n.description_vi,
                description_en=n.description_en,
                legacy_user_class=n.legacy_user_class,
                sort_order=int(n.sort_order),
                is_active=bool(n.is_active),
                version=int(n.version),
                effective_at=n.effective_at,
                updated_at=n.updated_at,
                profile_usage_count=usage.get(n.code, 0),
                aliases=aliases_by_code.get(n.code, []),
            )
            for n in nodes
        ]
        return TaxonomyAdminSummaryResponse(
            total_groups=sum(1 for n in items if n.level == 1),
            total_sectors=sum(1 for n in items if n.level == 2),
            total_specializations=sum(1 for n in items if n.level == 3),
            active_nodes=sum(1 for n in items if n.is_active),
            inactive_nodes=sum(1 for n in items if not n.is_active),
            total_aliases=len(aliases),
            nodes=items,
        )

    @staticmethod
    async def create_node(
        db: AsyncSession,
        *,
        actor: AdminContext,
        req: TaxonomyNodeCreateRequest,
    ) -> TaxonomyNodeAdminItem:
        code = req.code.strip().lower()
        existing = await db.scalar(select(TaxonomyNode).where(TaxonomyNode.code == code))
        if existing is not None:
            raise AppException(
                code="TAXONOMY_CODE_EXISTS",
                message=f"Taxonomy code '{code}' already exists.",
                status_code=status.HTTP_409_CONFLICT,
            )

        existing_alias = await db.scalar(
            select(TaxonomyAlias).where(TaxonomyAlias.old_code == code)
        )
        if existing_alias is not None:
            raise AppException(
                code="TAXONOMY_CODE_CONFLICTS_ALIAS",
                message=f"Code '{code}' conflicts with an existing taxonomy alias.",
                status_code=status.HTTP_409_CONFLICT,
            )

        parent_code = req.parent_code.strip().lower() if req.parent_code else None
        if req.level == 1:
            if parent_code is not None:
                raise AppException(
                    code="INVALID_TAXONOMY_PARENT",
                    message="Level 1 industry groups must not specify a parent_code.",
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                )
        else:
            if not parent_code:
                raise AppException(
                    code="INVALID_TAXONOMY_PARENT",
                    message=f"Level {req.level} nodes require a Level {req.level - 1} parent_code.",
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                )
            parent = await db.scalar(
                select(TaxonomyNode).where(
                    TaxonomyNode.code == parent_code,
                    TaxonomyNode.deleted_at.is_(None),
                )
            )
            if parent is None or int(parent.level) != req.level - 1:
                raise AppException(
                    code="INVALID_TAXONOMY_PARENT",
                    message=(
                        f"Parent '{parent_code}' must be an existing Level {req.level - 1} node."
                    ),
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                )

        now = datetime.now(UTC)
        node = TaxonomyNode(
            id=uuid.uuid4(),
            code=code,
            level=req.level,
            parent_code=parent_code,
            name_vi=req.name_vi.strip(),
            name_en=req.name_en.strip(),
            description_vi=req.description_vi.strip() if req.description_vi else None,
            description_en=req.description_en.strip() if req.description_en else None,
            legacy_user_class=req.legacy_user_class,
            sort_order=req.sort_order,
            is_active=req.is_active,
            version=1,
            effective_at=now,
            created_at=now,
            updated_at=now,
        )
        db.add(node)
        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="taxonomy.node.created",
            resource_type="taxonomy_node",
            resource_id=str(node.id),
            after={
                "code": node.code,
                "level": node.level,
                "parent_code": node.parent_code,
                "name_vi": node.name_vi,
                "name_en": node.name_en,
            },
        )
        await db.commit()
        return TaxonomyNodeAdminItem(
            id=node.id,
            code=node.code,
            level=int(node.level),
            parent_code=node.parent_code,
            name_vi=node.name_vi,
            name_en=node.name_en,
            description_vi=node.description_vi,
            description_en=node.description_en,
            legacy_user_class=node.legacy_user_class,
            sort_order=int(node.sort_order),
            is_active=bool(node.is_active),
            version=int(node.version),
            effective_at=node.effective_at,
            updated_at=node.updated_at,
            profile_usage_count=0,
            aliases=[],
        )

    @staticmethod
    async def update_node(
        db: AsyncSession,
        *,
        actor: AdminContext,
        node_id: uuid.UUID,
        req: TaxonomyNodeUpdateRequest,
    ) -> TaxonomyNodeAdminItem:
        node = await db.scalar(
            select(TaxonomyNode).where(
                TaxonomyNode.id == node_id,
                TaxonomyNode.deleted_at.is_(None),
            )
        )
        if node is None:
            raise AppException(
                code="TAXONOMY_NODE_NOT_FOUND",
                message="Taxonomy node not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        before = {
            "name_vi": node.name_vi,
            "name_en": node.name_en,
            "is_active": bool(node.is_active),
            "sort_order": int(node.sort_order),
            "version": int(node.version),
        }
        now = datetime.now(UTC)
        if req.name_vi is not None:
            node.name_vi = req.name_vi.strip()
        if req.name_en is not None:
            node.name_en = req.name_en.strip()
        if req.description_vi is not None:
            node.description_vi = req.description_vi.strip() or None
        if req.description_en is not None:
            node.description_en = req.description_en.strip() or None
        if req.legacy_user_class is not None:
            node.legacy_user_class = req.legacy_user_class
        if req.sort_order is not None:
            node.sort_order = req.sort_order
        if req.is_active is not None:
            node.is_active = req.is_active
        node.version = int(node.version) + 1
        node.updated_at = now

        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="taxonomy.node.updated",
            resource_type="taxonomy_node",
            resource_id=str(node.id),
            before=before,
            after={
                "name_vi": node.name_vi,
                "name_en": node.name_en,
                "is_active": bool(node.is_active),
                "sort_order": int(node.sort_order),
                "version": int(node.version),
            },
            reason=req.reason,
        )
        await db.commit()
        usage = await TaxonomyMasterService._compute_usage_counts(db)
        return TaxonomyNodeAdminItem(
            id=node.id,
            code=node.code,
            level=int(node.level),
            parent_code=node.parent_code,
            name_vi=node.name_vi,
            name_en=node.name_en,
            description_vi=node.description_vi,
            description_en=node.description_en,
            legacy_user_class=node.legacy_user_class,
            sort_order=int(node.sort_order),
            is_active=bool(node.is_active),
            version=int(node.version),
            effective_at=node.effective_at,
            updated_at=node.updated_at,
            profile_usage_count=usage.get(node.code, 0),
            aliases=[],
        )

    @staticmethod
    async def delete_node(
        db: AsyncSession,
        *,
        actor: AdminContext,
        node_id: uuid.UUID,
    ) -> dict[str, Any]:
        """Soft-delete unused taxonomy node; block if children or user profiles reference it."""
        node = await db.scalar(
            select(TaxonomyNode).where(
                TaxonomyNode.id == node_id,
                TaxonomyNode.deleted_at.is_(None),
            )
        )
        if node is None:
            raise AppException(
                code="TAXONOMY_NODE_NOT_FOUND",
                message="Taxonomy node not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        child_count = int(
            (
                await db.scalar(
                    select(func.count(TaxonomyNode.id)).where(
                        TaxonomyNode.parent_code == node.code,
                        TaxonomyNode.deleted_at.is_(None),
                    )
                )
            )
            or 0
        )
        if child_count > 0:
            raise AppException(
                code="TAXONOMY_HAS_CHILDREN",
                message=(
                    f"Cannot delete '{node.code}' while {child_count} child node(s) exist. "
                    "Deactivate or remove children first."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )

        usage = await TaxonomyMasterService._compute_usage_counts(db)
        ref_count = usage.get(node.code, 0)
        if ref_count > 0:
            raise AppException(
                code="TAXONOMY_IN_USE",
                message=(
                    f"Cannot delete '{node.code}' because {ref_count} user profile(s) "
                    "reference it. Set is_active=false to hide it from new selections "
                    "while preserving history."
                ),
                status_code=status.HTTP_409_CONFLICT,
            )

        now = datetime.now(UTC)
        node.is_active = False
        node.deleted_at = now
        node.updated_at = now
        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="taxonomy.node.soft_deleted",
            resource_type="taxonomy_node",
            resource_id=str(node.id),
            before={"code": node.code, "is_active": True},
            after={"code": node.code, "is_active": False, "deleted_at": now.isoformat()},
        )
        await db.commit()
        return {"id": str(node.id), "code": node.code, "deleted": True}

    @staticmethod
    async def create_alias(
        db: AsyncSession,
        *,
        actor: AdminContext,
        req: TaxonomyAliasCreateRequest,
    ) -> TaxonomyAliasItem:
        old_code = req.old_code.strip().lower()
        canonical_code = req.canonical_code.strip().lower()

        target = await db.scalar(
            select(TaxonomyNode).where(
                TaxonomyNode.code == canonical_code,
                TaxonomyNode.deleted_at.is_(None),
            )
        )
        if target is None:
            raise AppException(
                code="CANONICAL_NODE_NOT_FOUND",
                message=f"Canonical taxonomy code '{canonical_code}' not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        dup = await db.scalar(
            select(TaxonomyAlias).where(TaxonomyAlias.old_code == old_code)
        )
        if dup is not None:
            raise AppException(
                code="ALIAS_ALREADY_EXISTS",
                message=f"Alias '{old_code}' already exists.",
                status_code=status.HTTP_409_CONFLICT,
            )

        now = datetime.now(UTC)
        alias = TaxonomyAlias(
            id=uuid.uuid4(),
            old_code=old_code,
            canonical_code=canonical_code,
            alias_vi=req.alias_vi.strip() if req.alias_vi else None,
            alias_en=req.alias_en.strip() if req.alias_en else None,
            reason=req.reason.strip() if req.reason else None,
            effective_at=now,
            created_by=actor.user.id,
            created_at=now,
        )
        db.add(alias)
        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="taxonomy.alias.created",
            resource_type="taxonomy_alias",
            resource_id=str(alias.id),
            after={"old_code": old_code, "canonical_code": canonical_code},
            reason=req.reason,
        )
        await db.commit()
        return TaxonomyAliasItem(
            id=alias.id,
            old_code=alias.old_code,
            canonical_code=alias.canonical_code,
            alias_vi=alias.alias_vi,
            alias_en=alias.alias_en,
            reason=alias.reason,
            effective_at=alias.effective_at,
            created_at=alias.created_at,
        )

    @staticmethod
    async def delete_alias(
        db: AsyncSession,
        *,
        actor: AdminContext,
        alias_id: uuid.UUID,
    ) -> dict[str, Any]:
        alias = await db.scalar(select(TaxonomyAlias).where(TaxonomyAlias.id == alias_id))
        if alias is None:
            raise AppException(
                code="ALIAS_NOT_FOUND",
                message="Taxonomy alias not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        old_code = alias.old_code
        canonical = alias.canonical_code
        await db.delete(alias)
        await record_admin_audit(
            db,
            actor=actor.user,
            actor_roles=sorted(actor.roles),
            action="taxonomy.alias.deleted",
            resource_type="taxonomy_alias",
            resource_id=str(alias_id),
            before={"old_code": old_code, "canonical_code": canonical},
        )
        await db.commit()
        return {"id": str(alias_id), "deleted": True}
