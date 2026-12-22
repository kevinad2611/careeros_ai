"""Phase 12 Stage 5: B2B Employer Billing, Credit Wallet & Strict Quota Enforcement."""

import asyncio
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.employer.models import (
    EmployerAccount,
    EmployerB2BOrder,
    EmployerB2BPlan,
    EmployerWallet,
)

_PLAN_SEED_LOCK = asyncio.Lock()

B2B_PLANS_SEED: list[dict[str, Any]] = [
    {
        "code": "b2b_per_post",
        "name_vi": "Gói Lẻ Theo Tin Đăng (14 ngày)",
        "description_vi": (
            "Phù hợp cơ sở nhỏ tuyển 1 vị trí cụ thể. Gồm 1 tin tuyển dụng và 10 lượt mời ứng viên."
        ),
        "billing_model": "per_post",
        "price_vnd": 199_000,
        "duration_days": 14,
        "job_post_credits": 1,
        "candidate_search_credits": 10,
        "sort_order": 1,
    },
    {
        "code": "b2b_candidate_50",
        "name_vi": "Gói Theo Số Lượng Ứng Viên (50 lượt · 30 ngày)",
        "description_vi": (
            "Tập trung lọc chủ động và gửi lời mời phỏng vấn tới 50 ứng viên khớp khu vực nhà máy."
        ),
        "billing_model": "per_candidate_pack",
        "price_vnd": 590_000,
        "duration_days": 30,
        "job_post_credits": 2,
        "candidate_search_credits": 50,
        "sort_order": 2,
    },
    {
        "code": "b2b_daily",
        "name_vi": "Gói Tuyển Gấp Theo Ngày (24 giờ)",
        "description_vi": (
            "Đáp ứng nhu cầu bổ sung công nhân thời vụ/ca gấp trong ngày: 1 tin + 15 lượt lọc/mời."
        ),
        "billing_model": "daily",
        "price_vnd": 99_000,
        "duration_days": 1,
        "job_post_credits": 1,
        "candidate_search_credits": 15,
        "sort_order": 3,
    },
    {
        "code": "b2b_weekly",
        "name_vi": "Gói KCN Theo Tuần (7 ngày)",
        "description_vi": (
            "Tuyển nhanh dây chuyền mới trong tuần: 3 tin tuyển dụng + 40 lượt lọc/mời ứng viên."
        ),
        "billing_model": "weekly",
        "price_vnd": 349_000,
        "duration_days": 7,
        "job_post_credits": 3,
        "candidate_search_credits": 40,
        "sort_order": 4,
    },
    {
        "code": "b2b_monthly",
        "name_vi": "Gói Doanh Nghiệp Theo Tháng (30 ngày)",
        "description_vi": (
            "Tối ưu cho nhà máy/SME tuyển liên tục: 10 tin tuyển dụng + 150 lượt lọc/mời ứng viên."
        ),
        "billing_model": "monthly",
        "price_vnd": 990_000,
        "duration_days": 30,
        "job_post_credits": 10,
        "candidate_search_credits": 150,
        "sort_order": 5,
    },
    {
        "code": "b2b_quarterly",
        "name_vi": "Gói Nhà Máy Theo Quý (90 ngày)",
        "description_vi": (
            "Tiết kiệm 16% cho KCN/nhà xưởng lớn: 35 tin tuyển dụng + 500 lượt lọc/mời ứng viên."
        ),
        "billing_model": "quarterly",
        "price_vnd": 2_490_000,
        "duration_days": 90,
        "job_post_credits": 35,
        "candidate_search_credits": 500,
        "sort_order": 6,
    },
    {
        "code": "b2b_yearly",
        "name_vi": "Gói Tập Đoàn / KCN Theo Năm (365 ngày)",
        "description_vi": (
            "Tiết kiệm 33% cho hệ thống nhiều nhà máy: 160 tin tuyển dụng + 2.500 lượt lọc/mời."
        ),
        "billing_model": "yearly",
        "price_vnd": 7_990_000,
        "duration_days": 365,
        "job_post_credits": 160,
        "candidate_search_credits": 2500,
        "sort_order": 7,
    },
]


class CreateB2BOrderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    plan_code: str = Field(..., min_length=3, max_length=48)


class ConfirmB2BOrderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str = Field(..., min_length=5, max_length=300)


class EmployerBillingService:
    @staticmethod
    async def ensure_plans_seeded(db: AsyncSession) -> None:
        count = int(await db.scalar(select(func.count(EmployerB2BPlan.id))) or 0)
        if count >= len(B2B_PLANS_SEED):
            return
        async with _PLAN_SEED_LOCK:
            count = int(await db.scalar(select(func.count(EmployerB2BPlan.id))) or 0)
            if count >= len(B2B_PLANS_SEED):
                return
            existing = set((await db.scalars(select(EmployerB2BPlan.code))).all())
            now = datetime.now(UTC)
            for item in B2B_PLANS_SEED:
                if item["code"] not in existing:
                    db.add(
                        EmployerB2BPlan(
                            id=uuid.uuid4(),
                            **item,
                            is_active=True,
                            created_at=now,
                            updated_at=now,
                        )
                    )
            await db.commit()

    @staticmethod
    async def get_or_create_wallet(db: AsyncSession, employer_id: uuid.UUID) -> EmployerWallet:
        wallet = await db.scalar(
            select(EmployerWallet).where(EmployerWallet.employer_id == employer_id)
        )
        if wallet is None:
            now = datetime.now(UTC)
            wallet = EmployerWallet(
                id=uuid.uuid4(),
                employer_id=employer_id,
                job_post_credits=0,
                candidate_credits=0,
                created_at=now,
                updated_at=now,
            )
            db.add(wallet)
            await db.flush()
        return wallet

    @classmethod
    async def require_and_consume_job_credit(
        cls,
        db: AsyncSession,
        employer_id: uuid.UUID,
    ) -> EmployerWallet:
        """Atomically enforce & deduct 1 job posting credit (402 if exhausted or expired)."""
        wallet = await cls.get_or_create_wallet(db, employer_id)
        now = datetime.now(UTC)
        if wallet.active_until is not None and wallet.active_until < now:
            raise AppException(
                code="EMPLOYER_PACKAGE_EXPIRED",
                message=(
                    "Gói dịch vụ tuyển dụng B2B đã hết hạn. "
                    "Vui lòng gia hạn tại mục Gói dịch vụ & Thanh toán B2B."
                ),
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
            )
        if int(wallet.job_post_credits or 0) < 1:
            raise AppException(
                code="EMPLOYER_CREDIT_REQUIRED",
                message=(
                    "Bạn cần mua gói dịch vụ B2B (theo tin, ngày, tuần, tháng, quý hoặc năm) "
                    "để đăng tin tuyển dụng."
                ),
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
            )
        wallet.job_post_credits -= 1
        wallet.updated_at = now
        return wallet

    @classmethod
    async def require_active_candidate_access(
        cls,
        db: AsyncSession,
        employer_id: uuid.UUID,
        *,
        consume_one: bool = False,
    ) -> EmployerWallet:
        """Enforce active B2B candidate search/invite credits (402 if 0 or expired)."""
        wallet = await cls.get_or_create_wallet(db, employer_id)
        now = datetime.now(UTC)
        if wallet.active_until is not None and wallet.active_until < now:
            raise AppException(
                code="EMPLOYER_PACKAGE_EXPIRED",
                message=(
                    "Gói dịch vụ tuyển dụng B2B đã hết hạn. "
                    "Vui lòng mua/gia hạn gói để tiếp tục lọc và mời ứng viên."
                ),
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
            )
        if int(wallet.candidate_credits or 0) < 1:
            raise AppException(
                code="EMPLOYER_CREDIT_REQUIRED",
                message=(
                    "Hết lượt lọc/mời ứng viên B2B. "
                    "Vui lòng mua Gói Ứng Viên hoặc Gói Thời Hạn tại mục Thanh toán B2B."
                ),
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
            )
        if consume_one:
            wallet.candidate_credits -= 1
            wallet.updated_at = now
        return wallet

    @classmethod
    async def get_billing_overview(
        cls,
        db: AsyncSession,
        user: User,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any]:
        await cls.ensure_plans_seeded(db)
        plans = list(
            (
                await db.scalars(
                    select(EmployerB2BPlan)
                    .where(EmployerB2BPlan.is_active.is_(True))
                    .order_by(EmployerB2BPlan.sort_order.asc())
                )
            ).all()
        )
        emp = employer or await db.scalar(
            select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
        )
        wallet_data: dict[str, Any] = {
            "job_post_credits": 0,
            "candidate_credits": 0,
            "active_plan_code": None,
            "active_until": None,
            "is_expired": False,
        }
        orders_data: list[dict[str, Any]] = []
        if emp is not None:
            wallet = await cls.get_or_create_wallet(db, emp.id)
            await db.commit()
            now = datetime.now(UTC)
            wallet_data = {
                "job_post_credits": int(wallet.job_post_credits or 0),
                "candidate_credits": int(wallet.candidate_credits or 0),
                "active_plan_code": wallet.active_plan_code,
                "active_until": wallet.active_until.isoformat() if wallet.active_until else None,
                "is_expired": bool(wallet.active_until and wallet.active_until < now),
            }
            orders = list(
                (
                    await db.scalars(
                        select(EmployerB2BOrder)
                        .where(EmployerB2BOrder.employer_id == emp.id)
                        .order_by(EmployerB2BOrder.created_at.desc())
                        .limit(20)
                    )
                ).all()
            )
            orders_data = [
                {
                    "id": str(o.id),
                    "order_code": o.order_code,
                    "plan_code": o.plan_code,
                    "billing_model": o.billing_model,
                    "amount_vnd": o.amount_vnd,
                    "job_post_credits": o.job_post_credits,
                    "candidate_credits": o.candidate_credits,
                    "duration_days": o.duration_days,
                    "payment_method": o.payment_method,
                    "payment_ref": o.payment_ref,
                    "checkout_url": o.checkout_url,
                    "status": o.status,
                    "paid_at": o.paid_at.isoformat() if o.paid_at else None,
                    "created_at": o.created_at.isoformat(),
                }
                for o in orders
            ]

        return {
            "wallet": wallet_data,
            "plans": [
                {
                    "code": p.code,
                    "name_vi": p.name_vi,
                    "description_vi": p.description_vi,
                    "billing_model": p.billing_model,
                    "price_vnd": p.price_vnd,
                    "duration_days": p.duration_days,
                    "job_post_credits": p.job_post_credits,
                    "candidate_search_credits": p.candidate_search_credits,
                }
                for p in plans
            ],
            "orders": orders_data,
        }

    @classmethod
    async def create_b2b_order(
        cls,
        db: AsyncSession,
        user: User,
        payload: CreateB2BOrderRequest,
        *,
        employer: EmployerAccount | None = None,
    ) -> dict[str, Any]:
        await cls.ensure_plans_seeded(db)
        emp = employer or await db.scalar(
            select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
        )
        if emp is None:
            raise AppException(
                code="EMPLOYER_NOT_REGISTERED",
                message="Vui lòng đăng ký thông tin doanh nghiệp trước khi mua gói B2B.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        plan = await db.scalar(
            select(EmployerB2BPlan).where(
                EmployerB2BPlan.code == payload.plan_code,
                EmployerB2BPlan.is_active.is_(True),
            )
        )
        if plan is None:
            raise AppException(
                code="B2B_PLAN_NOT_FOUND",
                message="Không tìm thấy gói dịch vụ B2B.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        now = datetime.now(UTC)
        short_hex = uuid.uuid4().hex[:6].upper()
        order_code = f"B2B-{now.strftime('%Y%m%d')}-{short_hex}"
        payment_ref = f"COSB2B{short_hex}"

        order = EmployerB2BOrder(
            id=uuid.uuid4(),
            order_code=order_code,
            employer_id=emp.id,
            plan_code=plan.code,
            billing_model=plan.billing_model,
            amount_vnd=plan.price_vnd,
            job_post_credits=plan.job_post_credits,
            candidate_credits=plan.candidate_search_credits,
            duration_days=plan.duration_days,
            payment_method="payos_vietqr",
            payment_ref=payment_ref,
            status="pending",
            created_at=now,
            updated_at=now,
        )
        db.add(order)
        await AuditService.log_event(
            db,
            action="employer.b2b_order.created",
            resource_type="employer_b2b_order",
            user_id=user.id,
            resource_id=order.id,
            metadata={
                "order_code": order_code,
                "plan_code": plan.code,
                "amount_vnd": plan.price_vnd,
            },
        )
        await db.commit()
        return {
            "id": str(order.id),
            "order_code": order.order_code,
            "plan_code": order.plan_code,
            "amount_vnd": order.amount_vnd,
            "payment_ref": order.payment_ref,
            "status": order.status,
            "job_post_credits": order.job_post_credits,
            "candidate_credits": order.candidate_credits,
            "duration_days": order.duration_days,
        }

    @classmethod
    async def list_admin_b2b_orders(cls, db: AsyncSession) -> list[dict[str, Any]]:
        rows = (
            await db.execute(
                select(EmployerB2BOrder, EmployerAccount)
                .join(EmployerAccount, EmployerAccount.id == EmployerB2BOrder.employer_id)
                .order_by(EmployerB2BOrder.created_at.desc())
                .limit(50)
            )
        ).all()
        return [
            {
                "id": str(o.id),
                "order_code": o.order_code,
                "company_name": emp.company_name,
                "tax_code": emp.tax_code,
                "plan_code": o.plan_code,
                "billing_model": o.billing_model,
                "amount_vnd": o.amount_vnd,
                "job_post_credits": o.job_post_credits,
                "candidate_credits": o.candidate_credits,
                "duration_days": o.duration_days,
                "payment_ref": o.payment_ref,
                "status": o.status,
                "created_at": o.created_at.isoformat(),
            }
            for o, emp in rows
        ]

    @classmethod
    async def admin_confirm_order_paid(
        cls,
        db: AsyncSession,
        ctx: AdminContext,
        order_id: uuid.UUID,
        payload: ConfirmB2BOrderRequest,
    ) -> dict[str, Any]:
        order = await db.get(EmployerB2BOrder, order_id)
        if order is None:
            raise AppException(
                code="B2B_ORDER_NOT_FOUND",
                message="Không tìm thấy đơn hàng B2B.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if order.status == "paid":
            return {"id": str(order.id), "status": "paid", "idempotent": True}

        now = datetime.now(UTC)
        order.status = "paid"
        order.paid_at = now
        order.approved_by = ctx.user.id
        order.updated_at = now

        wallet = await cls.get_or_create_wallet(db, order.employer_id)
        wallet.job_post_credits = int(wallet.job_post_credits or 0) + int(order.job_post_credits)
        wallet.candidate_credits = int(wallet.candidate_credits or 0) + int(order.candidate_credits)
        wallet.active_plan_code = order.plan_code
        base_time = (
            wallet.active_until if (wallet.active_until and wallet.active_until > now) else now
        )
        wallet.active_until = base_time + timedelta(days=int(order.duration_days))
        wallet.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action="employer.b2b_order.confirmed_paid",
            resource_type="employer_b2b_order",
            resource_id=str(order.id),
            after={
                "order_code": order.order_code,
                "job_post_credits": wallet.job_post_credits,
                "candidate_credits": wallet.candidate_credits,
                "active_until": wallet.active_until.isoformat(),
            },
            reason=payload.reason.strip(),
        )
        await db.commit()
        return {
            "id": str(order.id),
            "status": "paid",
            "wallet_job_post_credits": wallet.job_post_credits,
            "wallet_candidate_credits": wallet.candidate_credits,
            "active_until": wallet.active_until.isoformat(),
        }
