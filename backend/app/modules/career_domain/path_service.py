"""Wave 2 Career Path Graph, DAG Promotion Cycle Validator & Regulatory Rules service."""

import uuid
from collections import defaultdict
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.career_domain.models import (
    CareerOccupation,
    CareerPathEdge,
    CareerPathNode,
    CareerPathVersion,
    RegulatoryRule,
    TransitionRequirement,
)
from app.modules.career_domain.schemas import (
    CareerPathEdgeItem,
    CareerPathGraphResponse,
    CareerPathNodeItem,
    CreateCareerPathEdgeRequest,
    CreateRegulatoryRuleRequest,
    RegulatoryRuleItem,
)

# Strictly DRAFT / UNVERIFIED cross-industry path templates for fallback before DB seeding
DRAFT_PATH_TEMPLATES: dict[str, CareerPathGraphResponse] = {
    "ot-technician": CareerPathGraphResponse(
        occupation_code="ot-technician",
        version=1,
        status="draft",
        nodes=[
            CareerPathNodeItem(
                id="n-ot-1",
                label_vi="Kỹ thuật viên OT Sơ cấp",
                label_en="Junior OT Technician",
                track_type="craft",
                pos_x=0,
                pos_y=120,
            ),
            CareerPathNodeItem(
                id="n-ot-2",
                label_vi="Kỹ thuật viên Tự động hóa / PLC",
                label_en="PLC / Automation Technician",
                track_type="craft",
                pos_x=240,
                pos_y=120,
            ),
            CareerPathNodeItem(
                id="n-ot-3-ic",
                label_vi="Chuyên gia Tự động hóa (IC)",
                label_en="Principal Automation Specialist (IC)",
                track_type="ic",
                pos_x=500,
                pos_y=40,
            ),
            CareerPathNodeItem(
                id="n-ot-3-mgr",
                label_vi="Giám sát Bảo trì / Quản lý Nhà máy",
                label_en="Maintenance Supervisor / Plant Manager",
                track_type="management",
                pos_x=500,
                pos_y=200,
            ),
        ],
        edges=[
            CareerPathEdgeItem(
                id="e-ot-1",
                from_node_id="n-ot-1",
                to_node_id="n-ot-2",
                edge_type="promotion",
                min_months=12,
                required_skills=["PLC cơ bản", "Đọc bản vẽ điện", "ATVSLĐ"],
                required_evidence=["Hoàn thành 10 ca bảo trì phòng ngừa độc lập"],
            ),
            CareerPathEdgeItem(
                id="e-ot-2-ic",
                from_node_id="n-ot-2",
                to_node_id="n-ot-3-ic",
                edge_type="promotion",
                min_months=24,
                required_skills=["SCADA/HMI", "Chẩn đoán lỗi dây chuyền", "Tối ưu OEE"],
                required_evidence=["Tài liệu cải tiến giảm downtime ≥ 15%"],
            ),
            CareerPathEdgeItem(
                id="e-ot-2-mgr",
                from_node_id="n-ot-2",
                to_node_id="n-ot-3-mgr",
                edge_type="promotion",
                min_months=24,
                required_skills=["Quản lý ca kíp", "Lập kế hoạch bảo trì", "Ngân sách vật tư"],
                required_evidence=["Điều phối nhóm kỹ thuật ≥ 5 người"],
            ),
        ],
        regulatory_rules=[],
    ),
    "registered-nurse": CareerPathGraphResponse(
        occupation_code="registered-nurse",
        version=1,
        status="draft",
        nodes=[
            CareerPathNodeItem(
                id="n-rn-1",
                label_vi="Điều dưỡng Thực hành",
                label_en="Clinical Nurse",
                track_type="craft",
                pos_x=0,
                pos_y=120,
            ),
            CareerPathNodeItem(
                id="n-rn-2-ic",
                label_vi="Điều dưỡng Chuyên khoa (IC)",
                label_en="Specialty Clinical Nurse (IC)",
                track_type="ic",
                pos_x=280,
                pos_y=40,
            ),
            CareerPathNodeItem(
                id="n-rn-2-mgr",
                label_vi="Điều dưỡng trưởng Khoa",
                label_en="Head Nurse / Ward Manager",
                track_type="management",
                pos_x=280,
                pos_y=200,
            ),
        ],
        edges=[
            CareerPathEdgeItem(
                id="e-rn-1",
                from_node_id="n-rn-1",
                to_node_id="n-rn-2-ic",
                edge_type="promotion",
                min_months=24,
                required_skills=["Quy trình chăm sóc chuyên khoa", "Kiểm soát nhiễm khuẩn"],
                required_evidence=["Giấy phép hành nghề khám chữa bệnh hợp lệ"],
            ),
            CareerPathEdgeItem(
                id="e-rn-2",
                from_node_id="n-rn-1",
                to_node_id="n-rn-2-mgr",
                edge_type="promotion",
                min_months=36,
                required_skills=["Quản lý điều dưỡng", "An toàn người bệnh"],
                required_evidence=["Chứng chỉ quản lý điều dưỡng & đánh giá thực hành"],
            ),
        ],
        regulatory_rules=[
            RegulatoryRuleItem(
                jurisdiction="VN",
                license_name_vi="Giấy phép hành nghề khám bệnh, chữa bệnh (Điều dưỡng)",
                license_name_en="Healthcare Practice License (Nursing)",
                issuing_authority="Bộ Y tế / Sở Y tế",
                verification_status="unverified",
            )
        ],
    ),
}


def has_promotion_cycle(edges: list[tuple[str, str, str]]) -> bool:
    """Return True if directed `promotion` edges form any cycle (3-color DFS)."""
    adj: dict[str, list[str]] = defaultdict(list)
    nodes: set[str] = set()
    for src, dst, etype in edges:
        if etype != "promotion":
            continue
        if src == dst:
            return True
        adj[src].append(dst)
        nodes.add(src)
        nodes.add(dst)

    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited

    def _dfs(u: str) -> bool:
        state[u] = 1
        for v in adj.get(u, []):
            st = state.get(v, 0)
            if st == 1:
                return True
            if st == 0 and _dfs(v):
                return True
        state[u] = 2
        return False

    return any(state.get(n, 0) == 0 and _dfs(n) for n in nodes)


class CareerPathService:
    """Manages multi-branch Career Path Graphs, DAG cycle validation & regulatory rules."""

    @staticmethod
    async def get_occupation_path_graph(
        db: AsyncSession,
        occupation_code: str,
    ) -> CareerPathGraphResponse:
        clean_code = occupation_code.strip().lower()
        try:
            occ = await db.scalar(
                select(CareerOccupation).where(
                    CareerOccupation.code == clean_code,
                    CareerOccupation.deleted_at.is_(None),
                )
            )
            if occ is not None:
                path_ver = await db.scalar(
                    select(CareerPathVersion)
                    .where(CareerPathVersion.occupation_id == occ.id)
                    .order_by(CareerPathVersion.version.desc())
                )
                rules = list(
                    (
                        await db.scalars(
                            select(RegulatoryRule).where(RegulatoryRule.occupation_id == occ.id)
                        )
                    ).all()
                )
                if path_ver is not None:
                    nodes = list(
                        (
                            await db.scalars(
                                select(CareerPathNode).where(
                                    CareerPathNode.path_version_id == path_ver.id
                                )
                            )
                        ).all()
                    )
                    edges = list(
                        (
                            await db.scalars(
                                select(CareerPathEdge).where(
                                    CareerPathEdge.path_version_id == path_ver.id
                                )
                            )
                        ).all()
                    )
                    edge_ids = [e.id for e in edges]
                    req_map: dict[uuid.UUID, TransitionRequirement] = {}
                    if edge_ids:
                        reqs = list(
                            (
                                await db.scalars(
                                    select(TransitionRequirement).where(
                                        TransitionRequirement.edge_id.in_(edge_ids)
                                    )
                                )
                            ).all()
                        )
                        req_map = {r.edge_id: r for r in reqs}

                    return CareerPathGraphResponse(
                        occupation_code=clean_code,
                        path_version_id=str(path_ver.id),
                        version=int(path_ver.version),
                        status=path_ver.status,
                        nodes=[
                            CareerPathNodeItem(
                                id=str(n.id),
                                label_vi=n.label_vi,
                                label_en=n.label_en,
                                track_type=n.track_type,
                                pos_x=int(n.pos_x),
                                pos_y=int(n.pos_y),
                            )
                            for n in nodes
                        ],
                        edges=[
                            CareerPathEdgeItem(
                                id=str(e.id),
                                from_node_id=str(e.from_node_id),
                                to_node_id=str(e.to_node_id),
                                edge_type=e.edge_type,  # type: ignore[arg-type]
                                min_months=int(req_map[e.id].min_months) if e.id in req_map else 12,
                                required_skills=[
                                    str(s)
                                    for s in (
                                        req_map[e.id].required_skills_json
                                        if e.id in req_map
                                        else []
                                    )
                                ],
                                required_evidence=[
                                    str(s)
                                    for s in (
                                        req_map[e.id].required_evidence_json
                                        if e.id in req_map
                                        else []
                                    )
                                ],
                                notes_vi=req_map[e.id].notes_vi if e.id in req_map else None,
                                notes_en=req_map[e.id].notes_en if e.id in req_map else None,
                            )
                            for e in edges
                        ],
                        regulatory_rules=[
                            RegulatoryRuleItem(
                                id=str(r.id),
                                jurisdiction=r.jurisdiction,
                                license_name_vi=r.license_name_vi,
                                license_name_en=r.license_name_en,
                                issuing_authority=r.issuing_authority,
                                verification_status=r.verification_status,
                                source_url=r.source_url,
                            )
                            for r in rules
                        ],
                    )
        except Exception:
            pass

        if clean_code in DRAFT_PATH_TEMPLATES:
            return DRAFT_PATH_TEMPLATES[clean_code]

        return CareerPathGraphResponse(
            occupation_code=clean_code,
            version=1,
            status="draft",
            nodes=[],
            edges=[],
            regulatory_rules=[],
        )

    @staticmethod
    async def add_path_edge(
        db: AsyncSession,
        ctx: AdminContext,
        path_version_id: uuid.UUID,
        payload: CreateCareerPathEdgeRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> CareerPathEdgeItem:
        path_ver = await db.scalar(
            select(CareerPathVersion).where(CareerPathVersion.id == path_version_id)
        )
        if path_ver is None:
            raise AppException(
                code="CAREER_PATH_VERSION_NOT_FOUND",
                message="Career path version not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if path_ver.status == "published":
            raise AppException(
                code="PUBLISHED_PATH_IMMUTABLE",
                message="Published career paths are immutable; create a new draft version.",
                status_code=status.HTTP_409_CONFLICT,
            )
        if payload.from_node_id == payload.to_node_id:
            raise AppException(
                code="PROMOTION_CYCLE_DETECTED",
                message="Self-loop edge is forbidden in career paths.",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        existing_edges = list(
            (
                await db.scalars(
                    select(CareerPathEdge).where(CareerPathEdge.path_version_id == path_version_id)
                )
            ).all()
        )
        edge_tuples = [
            (str(e.from_node_id), str(e.to_node_id), e.edge_type) for e in existing_edges
        ]
        edge_tuples.append((str(payload.from_node_id), str(payload.to_node_id), payload.edge_type))
        if has_promotion_cycle(edge_tuples):
            raise AppException(
                code="PROMOTION_CYCLE_DETECTED",
                message="Adding this promotion edge creates a cycle (DAG invariant violated).",
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            )

        now = datetime.now(UTC)
        edge = CareerPathEdge(
            id=uuid.uuid4(),
            path_version_id=path_version_id,
            from_node_id=payload.from_node_id,
            to_node_id=payload.to_node_id,
            edge_type=payload.edge_type,
            created_at=now,
        )
        db.add(edge)
        await db.flush()

        req = TransitionRequirement(
            id=uuid.uuid4(),
            edge_id=edge.id,
            min_months=payload.min_months,
            required_skills_json=payload.required_skills,
            required_evidence_json=payload.required_evidence,
            notes_vi=payload.notes_vi,
            notes_en=payload.notes_en,
            created_at=now,
            updated_at=now,
        )
        db.add(req)

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="career_domain.path_edge.created",
            resource_type="career_path_edge",
            resource_id=str(edge.id),
            after={
                "path_version_id": str(path_version_id),
                "from_node_id": str(payload.from_node_id),
                "to_node_id": str(payload.to_node_id),
                "edge_type": payload.edge_type,
            },
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return CareerPathEdgeItem(
            id=str(edge.id),
            from_node_id=str(edge.from_node_id),
            to_node_id=str(edge.to_node_id),
            edge_type=payload.edge_type,
            min_months=payload.min_months,
            required_skills=payload.required_skills,
            required_evidence=payload.required_evidence,
            notes_vi=payload.notes_vi,
            notes_en=payload.notes_en,
        )

    @staticmethod
    async def create_regulatory_rule(
        db: AsyncSession,
        ctx: AdminContext,
        payload: CreateRegulatoryRuleRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> RegulatoryRuleItem:
        """Create regulatory rule strictly as `unverified` until 2-person verification."""
        now = datetime.now(UTC)
        rule = RegulatoryRule(
            id=uuid.uuid4(),
            occupation_id=payload.occupation_id,
            jurisdiction=payload.jurisdiction.strip().upper(),
            license_name_vi=payload.license_name_vi.strip(),
            license_name_en=payload.license_name_en.strip(),
            issuing_authority=payload.issuing_authority,
            verification_status="unverified",
            source_url=payload.source_url,
            created_at=now,
            updated_at=now,
        )
        db.add(rule)
        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=ctx.roles,
            action="career_domain.regulatory_rule.created",
            resource_type="regulatory_rule",
            resource_id=str(rule.id),
            after={"jurisdiction": rule.jurisdiction, "verification_status": "unverified"},
            reason=payload.reason,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return RegulatoryRuleItem(
            id=str(rule.id),
            jurisdiction=rule.jurisdiction,
            license_name_vi=rule.license_name_vi,
            license_name_en=rule.license_name_en,
            issuing_authority=rule.issuing_authority,
            verification_status=rule.verification_status,
            source_url=rule.source_url,
        )
