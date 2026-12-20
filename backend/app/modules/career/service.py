import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.core.i18n import OutputLanguage, build_language_constraint
from app.modules.ai_gateway.embeddings import RoleBenchmarkStore
from app.modules.ai_gateway.schemas import AIFeature, PromptSpec
from app.modules.ai_gateway.seed_benchmarks import ROLE_BENCHMARKS
from app.modules.ai_gateway.service import AIGatewayService
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.career.models import CareerRoadmap, SkillGap
from app.modules.career.schemas import (
    CareerRoadmapLLMOutput,
    CareerRoadmapRequest,
    CareerRoadmapResponse,
    CareerStateResponse,
    CertificationSuggestion,
    DeliverableDraftLLMOutput,
    DeliverableDraftRequest,
    DeliverableDraftResponse,
    MissingSkillItem,
    RoadmapMilestone,
    RoadmapQuarter,
    SkillGapLLMOutput,
    SkillGapRequest,
    SkillGapResponse,
)
from app.modules.profile.service import ProfileService
from app.modules.profile.taxonomy import format_taxonomy_path
from app.modules.subscription.quota import enforce_ai_quota_for_user


class CareerService:
    """SF-04 AI Career Coach service (12-Month Roadmap & Skill Gap via AI Gateway + Qdrant)."""

    def __init__(
        self,
        ai_gateway: AIGatewayService | None = None,
        benchmark_store: RoleBenchmarkStore | None = None,
    ) -> None:
        self._ai_gateway = ai_gateway or AIGatewayService()
        self._benchmark_store = benchmark_store or RoleBenchmarkStore()

    async def _fetch_benchmarks(
        self,
        *,
        user_class: str,
        target_role: str,
        current_skills: list[str],
        industry_group_code: str | None = None,
    ) -> list[dict[str, Any]]:
        try:
            found = await self._benchmark_store.search_role_benchmarks(
                target_role=target_role,
                current_skills=current_skills,
                limit=2,
            )
            if found:
                return found
        except Exception:
            pass

        if industry_group_code:
            by_group = [
                b for b in ROLE_BENCHMARKS if b.get("industry_group_code") == industry_group_code
            ]
            if by_group:
                return by_group[:3]

        matched = [b for b in ROLE_BENCHMARKS if b.get("user_class") == user_class]
        return matched or ROLE_BENCHMARKS[:2]

    async def generate_roadmap(
        self,
        db: AsyncSession,
        user: User,
        payload: CareerRoadmapRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> CareerRoadmapResponse:
        profile = await ProfileService.get_full_profile(db, user)
        current_skills = [s.name for s in profile.skills]
        eff_group = payload.industry_group_code or profile.industry_group_code
        eff_sector = payload.industry_sector_code or (
            profile.industry_sector_code if not payload.industry_group_code else None
        )
        eff_spec = payload.specialization_code or (
            profile.specialization_code if not payload.industry_group_code else None
        )
        benchmarks = await self._fetch_benchmarks(
            user_class=user.user_class,
            target_role=payload.target_role,
            current_skills=current_skills,
            industry_group_code=eff_group,
        )

        taxonomy_path = format_taxonomy_path(
            eff_group,
            eff_sector,
            eff_spec,
            language=payload.language,
        )

        prompt_spec = PromptSpec(
            role=(
                "Principal Career Strategist and Industry Coach specializing in structured "
                "12-month career transitions across Technology & Data, Business/Marketing/"
                "Supply Chain, Engineering/Manufacturing/Construction, and Healthcare/Education/"
                "Services."
            ),
            context={
                "user_class": user.user_class,
                "career_taxonomy_path": taxonomy_path,
                "industry_group_code": eff_group,
                "industry_sector_code": eff_sector,
                "specialization_code": eff_spec,
                "current_role": payload.current_role,
                "target_role": payload.target_role,
                "output_language": payload.language.value,
                "current_skills": current_skills,
                "existing_certifications": [c.name for c in profile.certifications],
                "industry_benchmarks": benchmarks,
            },
            task=(
                "Create a structured 12-Month Career Roadmap (Q1 through Q4) transitioning the "
                "candidate from current_role to target_role with at least 12 concrete, measurable "
                "monthly actions (at least 1 per month 1..12) and 2 to 4 relevant certifications."
            ),
            constraints=[
                "Every milestone must include a concrete hands-on deliverable (lab, repo, doc).",
                "Do not suggest certifications the candidate already holds in CONTEXT.",
                "Align Q1=months 1-3, Q2=months 4-6, Q3=months 7-9, Q4=months 10-12.",
                build_language_constraint(
                    payload.language,
                    domain="career roadmap (title, action, deliverable, certification reason)",
                ),
            ],
            output_schema=CareerRoadmapLLMOutput.model_json_schema(),
            validation=[
                "roadmap array MUST contain at least 12 items covering months 1 to 12.",
                "certification_suggestions array MUST contain at least 2 industry certifications.",
            ],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.CAREER_ROADMAP,
            prompt_spec=prompt_spec,
            response_schema=CareerRoadmapLLMOutput,
        )
        output = gateway_res.data
        now = datetime.now(UTC)

        # Single-active-roadmap invariant: generating a new roadmap atomically
        # overwrites the user's prior roadmap(s) and stale skill gap analysis.
        deleted_gaps = await db.execute(delete(SkillGap).where(SkillGap.user_id == user.id))
        deleted_roadmaps = await db.execute(
            delete(CareerRoadmap).where(CareerRoadmap.user_id == user.id)
        )

        record = CareerRoadmap(
            id=uuid.uuid4(),
            user_id=user.id,
            resume_id=payload.resume_id,
            current_role=payload.current_role,
            target_role=payload.target_role,
            duration_months=12,
            roadmap=[m.model_dump(mode="json") for m in output.roadmap],
            certification_suggestions=[
                c.model_dump(mode="json") for c in output.certification_suggestions
            ],
            model_used=gateway_res.model,
            created_at=now,
            updated_at=now,
        )
        db.add(record)
        await db.flush()

        await AuditService.log_event(
            db,
            action="career.roadmap_generated",
            resource_type="career_roadmap",
            user_id=user.id,
            resource_id=record.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "current_role": payload.current_role,
                "target_role": payload.target_role,
                "actions_count": len(output.roadmap),
                "replaced_roadmaps_count": deleted_roadmaps.rowcount or 0,
                "replaced_skill_gaps_count": deleted_gaps.rowcount or 0,
            },
        )
        await db.commit()
        return self._map_roadmap(record)

    async def analyze_skill_gap(
        self,
        db: AsyncSession,
        user: User,
        payload: SkillGapRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> SkillGapResponse:
        is_paired_with_fresh_roadmap = False
        if payload.roadmap_id is not None:
            roadmap = await db.scalar(
                select(CareerRoadmap).where(
                    CareerRoadmap.id == payload.roadmap_id,
                    CareerRoadmap.user_id == user.id,
                )
            )
            existing_gap = await db.scalar(
                select(SkillGap.id).where(
                    SkillGap.roadmap_id == payload.roadmap_id,
                    SkillGap.user_id == user.id,
                )
            )
            if roadmap is not None and existing_gap is None:
                created_at = roadmap.created_at
                if created_at.tzinfo is None:
                    created_at = created_at.replace(tzinfo=UTC)
                if datetime.now(UTC) - created_at <= timedelta(seconds=120):
                    is_paired_with_fresh_roadmap = True

        if not is_paired_with_fresh_roadmap:
            await enforce_ai_quota_for_user(db, user.id)

        profile = await ProfileService.get_full_profile(db, user)
        merged_skills = list(
            dict.fromkeys(
                [s.strip() for s in payload.current_skills if s.strip()]
                + [s.name for s in profile.skills]
            )
        )
        eff_group = payload.industry_group_code or profile.industry_group_code
        eff_sector = payload.industry_sector_code or (
            profile.industry_sector_code if not payload.industry_group_code else None
        )
        eff_spec = payload.specialization_code or (
            profile.specialization_code if not payload.industry_group_code else None
        )
        benchmarks = await self._fetch_benchmarks(
            user_class=user.user_class,
            target_role=payload.target_role,
            current_skills=merged_skills,
            industry_group_code=eff_group,
        )

        taxonomy_path = format_taxonomy_path(
            eff_group,
            eff_sector,
            eff_spec,
            language=payload.language,
        )

        prompt_spec = PromptSpec(
            role=(
                "Principal Competency Architect performing role-specific Skill Gap Analysis "
                "calibrated to the candidate's 3-level career industry taxonomy."
            ),
            context={
                "user_class": user.user_class,
                "career_taxonomy_path": taxonomy_path,
                "industry_group_code": eff_group,
                "industry_sector_code": eff_sector,
                "specialization_code": eff_spec,
                "current_role": payload.current_role,
                "target_role": payload.target_role,
                "output_language": payload.language.value,
                "candidate_skills": merged_skills,
                "role_benchmarks": benchmarks,
            },
            task=(
                "Compare candidate_skills against target_role and role_benchmarks. Calculate "
                "readiness_score (0-100), list matched_skills, identify prioritized missing_skills "
                "(high/medium/low with current_level, required_level, recommended_action), and "
                "suggest target certifications."
            ),
            constraints=[
                "Ground missing_skills in role_benchmarks and real-world target_role expectations.",
                "Never classify a skill in candidate_skills as current_level='none'.",
                build_language_constraint(
                    payload.language,
                    domain="skill gap analysis (recommended_action, certification reason)",
                ),
            ],
            output_schema=SkillGapLLMOutput.model_json_schema(),
            validation=[
                "readiness_score must be an integer between 0 and 100.",
                "missing_skills must contain at least 1 prioritized gap.",
                "certification_suggestions must contain at least 2 entries.",
            ],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.SKILL_GAP_ANALYSIS,
            prompt_spec=prompt_spec,
            response_schema=SkillGapLLMOutput,
            billable=not is_paired_with_fresh_roadmap,
        )
        output = gateway_res.data
        now = datetime.now(UTC)

        resolved_roadmap_id = payload.roadmap_id
        if resolved_roadmap_id is None:
            active_roadmap_id = await db.scalar(
                select(CareerRoadmap.id)
                .where(CareerRoadmap.user_id == user.id)
                .order_by(CareerRoadmap.created_at.desc())
                .limit(1)
            )
            resolved_roadmap_id = active_roadmap_id

        # Keep at most 1 active SkillGap per user, tied to the active roadmap.
        await db.execute(delete(SkillGap).where(SkillGap.user_id == user.id))

        record = SkillGap(
            id=uuid.uuid4(),
            user_id=user.id,
            roadmap_id=resolved_roadmap_id,
            current_role=payload.current_role,
            target_role=payload.target_role,
            readiness_score=output.readiness_score,
            matched_skills=output.matched_skills,
            missing_skills=[m.model_dump(mode="json") for m in output.missing_skills],
            certification_suggestions=[
                c.model_dump(mode="json") for c in output.certification_suggestions
            ],
            model_used=gateway_res.model,
            created_at=now,
        )
        db.add(record)
        await db.flush()

        await AuditService.log_event(
            db,
            action="career.skill_gap_analyzed",
            resource_type="skill_gap",
            user_id=user.id,
            resource_id=record.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={"readiness_score": output.readiness_score},
        )
        await db.commit()
        return self._map_skill_gap(record)

    async def get_latest_career_state(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> CareerStateResponse:
        roadmap = await db.scalar(
            select(CareerRoadmap)
            .where(CareerRoadmap.user_id == user_id)
            .order_by(CareerRoadmap.created_at.desc())
            .limit(1)
        )
        if roadmap is not None:
            skill_gap = await db.scalar(
                select(SkillGap)
                .where(
                    SkillGap.user_id == user_id,
                    SkillGap.roadmap_id == roadmap.id,
                )
                .order_by(SkillGap.created_at.desc())
                .limit(1)
            )
            if skill_gap is None:
                candidate = await db.scalar(
                    select(SkillGap)
                    .where(
                        SkillGap.user_id == user_id,
                        SkillGap.roadmap_id.is_(None),
                    )
                    .order_by(SkillGap.created_at.desc())
                    .limit(1)
                )
                if candidate is not None and candidate.target_role == roadmap.target_role:
                    skill_gap = candidate
        else:
            skill_gap = await db.scalar(
                select(SkillGap)
                .where(SkillGap.user_id == user_id)
                .order_by(SkillGap.created_at.desc())
                .limit(1)
            )
        return CareerStateResponse(
            latest_roadmap=self._map_roadmap(roadmap) if roadmap else None,
            latest_skill_gap=self._map_skill_gap(skill_gap) if skill_gap else None,
        )

    async def toggle_milestone(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        *,
        roadmap_id: uuid.UUID,
        index: int,
        completed: bool,
    ) -> CareerRoadmapResponse:
        roadmap = await db.scalar(
            select(CareerRoadmap).where(
                CareerRoadmap.id == roadmap_id,
                CareerRoadmap.user_id == user_id,
            )
        )
        if roadmap is None:
            raise AppException(
                code="ROADMAP_NOT_FOUND",
                message="Career roadmap was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        items = [dict(item) for item in roadmap.roadmap]
        if index >= len(items):
            raise AppException(
                code="INVALID_MILESTONE_INDEX",
                message="Milestone index out of range.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        items[index]["completed"] = completed
        roadmap.roadmap = items
        roadmap.updated_at = datetime.now(UTC)
        await db.commit()
        return self._map_roadmap(roadmap)

    async def draft_milestone_deliverable(
        self,
        db: AsyncSession,
        user: User,
        *,
        roadmap_id: uuid.UUID,
        payload: DeliverableDraftRequest,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> DeliverableDraftResponse:
        roadmap = await db.scalar(
            select(CareerRoadmap).where(
                CareerRoadmap.id == roadmap_id,
                CareerRoadmap.user_id == user.id,
            )
        )
        if roadmap is None:
            raise AppException(
                code="ROADMAP_NOT_FOUND",
                message="Career roadmap was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        milestones = list(roadmap.roadmap or [])
        if payload.index < 0 or payload.index >= len(milestones):
            raise AppException(
                code="INVALID_MILESTONE_INDEX",
                message="Milestone index is out of bounds.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        milestone = RoadmapMilestone.model_validate(milestones[payload.index])
        profile = await ProfileService.get_full_profile(db, user)
        taxonomy_path = format_taxonomy_path(
            profile.industry_group_code,
            profile.industry_sector_code,
            profile.specialization_code,
            language=payload.language,
        )

        prompt_spec = PromptSpec(
            role=(
                "Executive Career Coach and Practical Management Consultant helping professionals "
                "produce real workplace deliverable drafts (SOPs, budgets, policies, scorecards, "
                "project blueprints, dashboards)."
            ),
            context={
                "output_language": payload.language.value,
                "career_taxonomy_path": taxonomy_path,
                "current_role": roadmap.current_role,
                "target_role": roadmap.target_role,
                "candidate_name": profile.full_name,
                "candidate_skills": [s.name for s in profile.skills[:15]],
                "milestone_month": milestone.month,
                "milestone_quarter": milestone.quarter.value,
                "milestone_title": milestone.title,
                "milestone_action": milestone.action,
                "deliverable_name": milestone.deliverable,
            },
            task=(
                "Create an immediately usable, structured practical draft document for the "
                "specified deliverable_name: document_title, concise executive_summary, 3-6 "
                "concrete sections with actionable frameworks/tables/templates, and a 4-8 step "
                "action_checklist so the user can finish this deliverable at work right away."
            ),
            constraints=[
                (
                    "NEVER invent fake company revenue, confidential internal budgets, or "
                    "non-existent employer records. Wherever real company-specific numbers are "
                    "needed, use clear bracketed placeholders (e.g. [Nhập số liệu thực tế] or "
                    "[Insert actual figure])."
                ),
                "Tailor every framework and KPI strictly to target_role and career_taxonomy_path.",
                build_language_constraint(
                    payload.language,
                    domain=(
                        "deliverable draft (document_title, executive_summary, section headings, "
                        "section content, and action_checklist)"
                    ),
                ),
            ],
            output_schema=DeliverableDraftLLMOutput.model_json_schema(),
            validation=[
                "sections must contain at least 3 detailed, practical sections.",
                "action_checklist must contain at least 3 concrete execution steps.",
                "Every text field must strictly match output_language.",
            ],
        )

        gateway_res = await self._ai_gateway.execute(
            db,
            user_id=user.id,
            feature=AIFeature.DELIVERABLE_DRAFT,
            prompt_spec=prompt_spec,
            response_schema=DeliverableDraftLLMOutput,
        )
        draft = gateway_res.data

        is_vi = payload.language == OutputLanguage.VI
        checklist_title = "Danh sách bước thực hiện" if is_vi else "Execution Checklist"
        md_lines = [
            f"# {draft.document_title}",
            "",
            f"> {milestone.quarter.value} · {'Tháng' if is_vi else 'Month'} {milestone.month} | "
            f"{roadmap.current_role} → {roadmap.target_role}",
            "",
            draft.executive_summary,
            "",
        ]
        for sec in draft.sections:
            md_lines.extend([f"## {sec.heading}", "", sec.content, ""])
        md_lines.extend([f"## {checklist_title}", ""])
        for step in draft.action_checklist:
            md_lines.append(f"- [ ] {step}")

        await AuditService.log_event(
            db,
            action="career.deliverable_drafted",
            resource_type="career_roadmap",
            user_id=user.id,
            resource_id=roadmap.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "milestone_index": payload.index,
                "month": milestone.month,
                "language": payload.language.value,
                "model_used": gateway_res.model,
            },
        )
        await db.commit()

        return DeliverableDraftResponse(
            roadmap_id=roadmap.id,
            milestone_index=payload.index,
            month=milestone.month,
            quarter=RoadmapQuarter(milestone.quarter.value),
            milestone_title=milestone.title,
            deliverable_name=milestone.deliverable,
            document_title=draft.document_title,
            executive_summary=draft.executive_summary,
            sections=draft.sections,
            action_checklist=draft.action_checklist,
            markdown_content="\n".join(md_lines),
            language=payload.language,
            model_used=gateway_res.model,
            latency_ms=gateway_res.latency_ms,
        )

    @staticmethod
    def _map_roadmap(row: CareerRoadmap) -> CareerRoadmapResponse:
        return CareerRoadmapResponse(
            roadmap_id=row.id,
            current_role=row.current_role,
            target_role=row.target_role,
            duration_months=row.duration_months,
            roadmap=[RoadmapMilestone.model_validate(item) for item in row.roadmap],
            certification_suggestions=[
                CertificationSuggestion.model_validate(c) for c in row.certification_suggestions
            ],
            model_used=row.model_used,
            created_at=row.created_at,
        )

    @staticmethod
    def _map_skill_gap(row: SkillGap) -> SkillGapResponse:
        return SkillGapResponse(
            skill_gap_id=row.id,
            current_role=row.current_role,
            target_role=row.target_role,
            readiness_score=row.readiness_score,
            matched_skills=[str(s) for s in row.matched_skills],
            missing_skills=[MissingSkillItem.model_validate(m) for m in row.missing_skills],
            certification_suggestions=[
                CertificationSuggestion.model_validate(c) for c in row.certification_suggestions
            ],
            model_used=row.model_used,
            created_at=row.created_at,
        )
