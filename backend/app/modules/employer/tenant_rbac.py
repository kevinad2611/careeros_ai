"""Phase 12 Stage 6: Strict Multi-Tenant Employer Isolation & 5-Tier Hierarchical B2B RBAC.

Security invariants:
- Deny-by-default: pure candidates (no active `employer_members` row) get
  `403 EMPLOYER_ACCESS_REQUIRED`.
- Cross-tenant isolation: `employer_id` is ALWAYS derived from the verified
  JWT -> `employer_members` row, NEVER from client-supplied payloads or params.
- Privilege escalation guard: `hr_admin` cannot create/modify/deactivate `owner`; no user can
  modify their own role or deactivate themselves; last active `owner` cannot be demoted.
"""

import re
import uuid
from collections.abc import Callable, Coroutine
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import Depends, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AppException
from app.core.security import AuthenticatedUser, get_current_user
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.auth.schemas import UserClass
from app.modules.auth.service import AuthService
from app.modules.auth.supabase_client import SupabaseAuthClient
from app.modules.employer.billing_service import EmployerBillingService
from app.modules.employer.models import EmployerAccount, EmployerMember
from app.modules.location.models import VnAdminProvince
from app.modules.location.service import LocationService
from app.modules.profile.service import ProfileService
from app.modules.subscription.service import SubscriptionService

_TAX_CODE_RE = re.compile(r"^\d{10}(-\d{3})?$")

EMPLOYER_ROLE_RANK: dict[str, int] = {
    "owner": 50,
    "hr_admin": 40,
    "recruiter": 30,
    "hiring_manager": 20,
    "interviewer": 10,
}

EMPLOYER_ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "owner": frozenset(
        {
            "company:read",
            "company:write",
            "billing:read",
            "billing:manage",
            "team:manage",
            "jobs:read",
            "jobs:write",
            "candidates:search",
            "invitations:read",
            "invitations:send",
            "invitations:outcome",
        }
    ),
    "hr_admin": frozenset(
        {
            "company:read",
            "company:write",
            "billing:read",
            "billing:manage",
            "team:manage",
            "jobs:read",
            "jobs:write",
            "candidates:search",
            "invitations:read",
            "invitations:send",
            "invitations:outcome",
        }
    ),
    "recruiter": frozenset(
        {
            "company:read",
            "billing:read",
            "jobs:read",
            "jobs:write",
            "candidates:search",
            "invitations:read",
            "invitations:send",
        }
    ),
    "hiring_manager": frozenset(
        {
            "company:read",
            "billing:read",
            "jobs:read",
            "candidates:search",
            "invitations:read",
            "invitations:outcome",
        }
    ),
    "interviewer": frozenset(
        {
            "company:read",
            "jobs:read",
            "invitations:read",
        }
    ),
}

EMPLOYER_ROLE_CATALOG: list[dict[str, Any]] = [
    {
        "code": "owner",
        "label_vi": "Chủ Doanh nghiệp (Owner)",
        "desc_vi": "Toàn quyền quản trị công ty, gói B2B, nhân sự nội bộ và tuyển dụng.",
    },
    {
        "code": "hr_admin",
        "label_vi": "Giám đốc / Trưởng phòng Nhân sự (HR Admin)",
        "desc_vi": "Quản lý hồ sơ công ty, gói B2B, tạo tài khoản cấp dưới và duyệt kết quả.",
    },
    {
        "code": "recruiter",
        "label_vi": "Chuyên viên Tuyển dụng (Recruiter)",
        "desc_vi": "Đăng tin tuyển dụng, lọc ứng viên khớp tin và gửi lời mời phỏng vấn.",
    },
    {
        "code": "hiring_manager",
        "label_vi": "Quản lý Bộ phận / Xưởng (Hiring Manager)",
        "desc_vi": (
            "Xem ứng viên phù hợp, theo dõi phỏng vấn và chốt kết quả Trúng tuyển / Không đạt."
        ),
    },
    {
        "code": "interviewer",
        "label_vi": "Người Phỏng vấn (Interviewer)",
        "desc_vi": "Chỉ xem danh sách tin và lịch mời phỏng vấn (chế độ chỉ đọc, không sửa/xóa).",
    },
]


@dataclass(frozen=True)
class EmployerContext:
    user: User
    employer: EmployerAccount
    member: EmployerMember
    role: str
    permissions: frozenset[str]


async def resolve_employer_context(
    db: AsyncSession,
    user: User,
) -> EmployerContext:
    """Resolve the caller's single isolated Employer tenant and RBAC permissions."""
    member = await db.scalar(
        select(EmployerMember).where(
            EmployerMember.user_id == user.id,
            EmployerMember.is_active.is_(True),
        )
    )
    employer: EmployerAccount | None = None
    if member is not None:
        employer = await db.get(EmployerAccount, member.employer_id)
    else:
        # Backward-compat bootstrap for existing Stage 3 employer owners
        employer = await db.scalar(
            select(EmployerAccount).where(EmployerAccount.owner_user_id == user.id)
        )
        if employer is not None:
            now = datetime.now(UTC)
            member = EmployerMember(
                id=uuid.uuid4(),
                employer_id=employer.id,
                user_id=user.id,
                role="owner",
                department="Ban Giám đốc",
                is_active=True,
                created_at=now,
                updated_at=now,
            )
            db.add(member)
            await db.commit()

    if member is None or employer is None:
        raise AppException(
            code="EMPLOYER_ACCESS_REQUIRED",
            message=(
                "Tài khoản này không thuộc phân hệ Nhà tuyển dụng B2B. "
                "Vui lòng đăng ký tài khoản Doanh nghiệp tại /employer/register."
            ),
            status_code=status.HTTP_403_FORBIDDEN,
        )

    perms = EMPLOYER_ROLE_PERMISSIONS.get(member.role, frozenset())
    return EmployerContext(
        user=user,
        employer=employer,
        member=member,
        role=member.role,
        permissions=perms,
    )


def require_employer_permission(
    permission: str,
) -> Callable[..., Coroutine[Any, Any, EmployerContext]]:
    """FastAPI dependency enforcing tenant isolation + granular B2B permission."""

    async def _dep(
        current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
        db: Annotated[AsyncSession, Depends(get_db)],
    ) -> EmployerContext:
        user = await AuthService.get_user_by_supabase_uid(db, current_user.user_id)
        ctx = await resolve_employer_context(db, user)
        if permission not in ctx.permissions:
            raise AppException(
                code="EMPLOYER_PERMISSION_DENIED",
                message=(
                    f"Vai trò '{ctx.role}' của bạn không có quyền '{permission}' "
                    "trong doanh nghiệp này."
                ),
                status_code=status.HTTP_403_FORBIDDEN,
            )
        return ctx

    return _dep


class EmployerStep1RegisterRequest(BaseModel):
    """Step 1 of 2-step B2B onboarding: lightweight login account creation only."""

    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., min_length=5, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=120)
    contact_phone: str = Field(..., min_length=8, max_length=24)


class EmployerPublicRegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., min_length=5, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=120)
    company_name: str = Field(..., min_length=3, max_length=200)
    tax_code: str = Field(..., min_length=10, max_length=14)
    business_type: str = Field(
        default="factory",
        pattern=r"^(factory|enterprise|workshop|logistics_warehouse|service_retail)$",
    )
    contact_phone: str = Field(..., min_length=8, max_length=24)
    province_code: str = Field(..., min_length=2, max_length=16)
    ward_code: str | None = Field(default=None, max_length=24)
    industrial_zone_code: str | None = Field(default=None, max_length=48)
    street_address: str | None = Field(default=None, max_length=255)


class CreateEmployerTeamMemberRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., min_length=5, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=8, max_length=128)
    role: str = Field(
        ...,
        pattern=r"^(owner|hr_admin|recruiter|hiring_manager|interviewer)$",
    )
    department: str | None = Field(default=None, max_length=100)


class UpdateEmployerTeamMemberRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: str | None = Field(
        default=None,
        pattern=r"^(owner|hr_admin|recruiter|hiring_manager|interviewer)$",
    )
    department: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None


class EmployerAuthAndTeamService:
    @staticmethod
    async def register_employer_account_step1(
        db: AsyncSession,
        payload: EmployerStep1RegisterRequest,
        *,
        supabase_client: SupabaseAuthClient | None = None,
    ) -> dict[str, Any]:
        """Step 1: Create B2B Owner login account + draft EmployerAccount (kyc_status='draft')."""
        clean_email = str(payload.email).strip().lower()
        if await db.scalar(select(User).where(User.email == clean_email)) is not None:
            raise AppException(
                code="EMAIL_ALREADY_EXISTS",
                message="Email này đã được đăng ký trên hệ thống.",
                status_code=status.HTTP_409_CONFLICT,
            )

        sb = supabase_client or SupabaseAuthClient()
        signup_res = await sb.signup(
            email=clean_email,
            password=payload.password,
            full_name=payload.full_name.strip(),
            user_class=UserClass.EMPLOYER.value,
        )

        now = datetime.now(UTC)
        user = User(
            id=uuid.uuid4(),
            supabase_uid=uuid.UUID(signup_res.supabase_uid),
            email=clean_email,
            full_name=payload.full_name.strip(),
            user_class=UserClass.EMPLOYER.value,
            email_verified=signup_res.email_verified,
        )
        db.add(user)
        await db.flush()

        await ProfileService.initialize_empty_profile(db, user.id)
        await SubscriptionService.initialize_free_subscription(db, user.id)

        emp = EmployerAccount(
            id=uuid.uuid4(),
            owner_user_id=user.id,
            company_name=None,
            tax_code=None,
            legal_representative=None,
            business_sector=None,
            business_type="enterprise",
            contact_person=payload.full_name.strip(),
            contact_phone=payload.contact_phone.strip(),
            contact_email=clean_email,
            kyc_status="draft",
            created_at=now,
            updated_at=now,
        )
        db.add(emp)
        await db.flush()

        member = EmployerMember(
            id=uuid.uuid4(),
            employer_id=emp.id,
            user_id=user.id,
            role="owner",
            department="Ban Giám đốc",
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        db.add(member)
        await EmployerBillingService.get_or_create_wallet(db, emp.id)

        await AuditService.log_event(
            db,
            action="employer.auth.step1_registered",
            resource_type="employer_account",
            user_id=user.id,
            resource_id=emp.id,
            metadata={"role": "owner", "kyc_status": "draft"},
        )
        await db.commit()
        return {
            "user_id": str(user.id),
            "employer_id": str(emp.id),
            "email": user.email,
            "full_name": user.full_name,
            "kyc_status": "draft",
            "role": "owner",
        }

    @staticmethod
    async def register_employer_owner(
        db: AsyncSession,
        payload: EmployerPublicRegisterRequest,
        *,
        supabase_client: SupabaseAuthClient | None = None,
    ) -> dict[str, Any]:
        clean_tax = payload.tax_code.strip()
        if not _TAX_CODE_RE.match(clean_tax):
            raise AppException(
                code="INVALID_TAX_CODE",
                message="Mã số thuế phải gồm 10 chữ số (hoặc 10 chữ số + -XXX).",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        await LocationService.ensure_seeded(db)
        if (
            await db.scalar(
                select(VnAdminProvince).where(VnAdminProvince.code == payload.province_code)
            )
            is None
        ):
            raise AppException(
                code="INVALID_PROVINCE_CODE",
                message="Mã Tỉnh/Thành phố không hợp lệ.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        clean_email = str(payload.email).strip().lower()
        if await db.scalar(select(User).where(User.email == clean_email)) is not None:
            raise AppException(
                code="EMAIL_ALREADY_EXISTS",
                message="Email này đã được đăng ký trên hệ thống.",
                status_code=status.HTTP_409_CONFLICT,
            )
        if (
            await db.scalar(select(EmployerAccount).where(EmployerAccount.tax_code == clean_tax))
            is not None
        ):
            raise AppException(
                code="TAX_CODE_ALREADY_REGISTERED",
                message="Mã số thuế doanh nghiệp này đã tồn tại trên hệ thống.",
                status_code=status.HTTP_409_CONFLICT,
            )

        sb = supabase_client or SupabaseAuthClient()
        signup_res = await sb.signup(
            email=clean_email,
            password=payload.password,
            full_name=payload.full_name.strip(),
            user_class=UserClass.EMPLOYER.value,
        )

        now = datetime.now(UTC)
        user = User(
            id=uuid.uuid4(),
            supabase_uid=uuid.UUID(signup_res.supabase_uid),
            email=clean_email,
            full_name=payload.full_name.strip(),
            user_class=UserClass.EMPLOYER.value,
            email_verified=signup_res.email_verified,
        )
        db.add(user)
        await db.flush()

        # Isolate employer user from candidate search pool (open_to_work=False)
        await ProfileService.initialize_empty_profile(db, user.id)
        await SubscriptionService.initialize_free_subscription(db, user.id)

        emp = EmployerAccount(
            id=uuid.uuid4(),
            owner_user_id=user.id,
            company_name=payload.company_name.strip(),
            tax_code=clean_tax,
            business_type=payload.business_type,
            contact_person=payload.full_name.strip(),
            contact_phone=payload.contact_phone.strip(),
            contact_email=clean_email,
            province_code=payload.province_code,
            ward_code=payload.ward_code or None,
            industrial_zone_code=payload.industrial_zone_code or None,
            street_address=(payload.street_address or "").strip() or None,
            kyc_status="pending",
            created_at=now,
            updated_at=now,
        )
        db.add(emp)
        await db.flush()

        member = EmployerMember(
            id=uuid.uuid4(),
            employer_id=emp.id,
            user_id=user.id,
            role="owner",
            department="Ban Giám đốc",
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        db.add(member)
        await EmployerBillingService.get_or_create_wallet(db, emp.id)

        await AuditService.log_event(
            db,
            action="employer.auth.registered",
            resource_type="employer_account",
            user_id=user.id,
            resource_id=emp.id,
            metadata={"tax_code": clean_tax, "role": "owner"},
        )
        await db.commit()
        return {
            "user_id": str(user.id),
            "employer_id": str(emp.id),
            "email": user.email,
            "company_name": emp.company_name,
            "kyc_status": emp.kyc_status,
            "role": "owner",
        }

    @staticmethod
    async def list_team_members(
        db: AsyncSession,
        ctx: EmployerContext,
    ) -> dict[str, Any]:
        rows = (
            await db.execute(
                select(EmployerMember, User)
                .join(User, User.id == EmployerMember.user_id)
                .where(EmployerMember.employer_id == ctx.employer.id)
                .order_by(EmployerMember.created_at.asc())
            )
        ).all()
        return {
            "members": [
                {
                    "id": str(m.id),
                    "user_id": str(u.id),
                    "email": u.email,
                    "full_name": u.full_name,
                    "role": m.role,
                    "department": m.department,
                    "is_active": bool(m.is_active),
                    "created_at": m.created_at.isoformat(),
                }
                for m, u in rows
            ],
            "role_catalog": EMPLOYER_ROLE_CATALOG,
            "my_role": ctx.role,
        }

    @staticmethod
    async def create_team_member(
        db: AsyncSession,
        ctx: EmployerContext,
        payload: CreateEmployerTeamMemberRequest,
        *,
        supabase_client: SupabaseAuthClient | None = None,
    ) -> dict[str, Any]:
        # Privilege escalation guard: hr_admin cannot provision owner
        if payload.role == "owner" and ctx.role != "owner":
            raise AppException(
                code="PRIVILEGE_ESCALATION_FORBIDDEN",
                message="Chỉ Chủ Doanh nghiệp (Owner) mới được cấp quyền Owner.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        clean_email = str(payload.email).strip().lower()
        if await db.scalar(select(User).where(User.email == clean_email)) is not None:
            raise AppException(
                code="EMAIL_ALREADY_EXISTS",
                message="Email này đã tồn tại trên hệ thống.",
                status_code=status.HTTP_409_CONFLICT,
            )

        sb = supabase_client or SupabaseAuthClient()
        signup_res = await sb.signup(
            email=clean_email,
            password=payload.password,
            full_name=payload.full_name.strip(),
            user_class=UserClass.EMPLOYER.value,
        )

        now = datetime.now(UTC)
        new_user = User(
            id=uuid.uuid4(),
            supabase_uid=uuid.UUID(signup_res.supabase_uid),
            email=clean_email,
            full_name=payload.full_name.strip(),
            user_class=UserClass.EMPLOYER.value,
            email_verified=signup_res.email_verified,
        )
        db.add(new_user)
        await db.flush()

        await ProfileService.initialize_empty_profile(db, new_user.id)
        await SubscriptionService.initialize_free_subscription(db, new_user.id)

        member = EmployerMember(
            id=uuid.uuid4(),
            employer_id=ctx.employer.id,
            user_id=new_user.id,
            role=payload.role,
            department=(payload.department or "").strip() or None,
            is_active=True,
            invited_by=ctx.user.id,
            created_at=now,
            updated_at=now,
        )
        db.add(member)
        await AuditService.log_event(
            db,
            action="employer.team.member_created",
            resource_type="employer_member",
            user_id=ctx.user.id,
            resource_id=member.id,
            metadata={
                "employer_id": str(ctx.employer.id),
                "target_email": new_user.email,
                "role": member.role,
            },
        )
        await db.commit()
        return {
            "id": str(member.id),
            "user_id": str(new_user.id),
            "email": new_user.email,
            "full_name": new_user.full_name,
            "role": member.role,
            "department": member.department,
            "is_active": True,
        }

    @staticmethod
    async def update_team_member(
        db: AsyncSession,
        ctx: EmployerContext,
        member_id: uuid.UUID,
        payload: UpdateEmployerTeamMemberRequest,
    ) -> dict[str, Any]:
        # STRICT TENANT ISOLATION: lookup MUST match ctx.employer.id
        target = await db.scalar(
            select(EmployerMember).where(
                EmployerMember.id == member_id,
                EmployerMember.employer_id == ctx.employer.id,
            )
        )
        if target is None:
            raise AppException(
                code="MEMBER_NOT_FOUND",
                message="Không tìm thấy nhân sự trong doanh nghiệp của bạn.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if target.user_id == ctx.user.id:
            raise AppException(
                code="SELF_MODIFICATION_FORBIDDEN",
                message="Không thể tự thay đổi vai trò hoặc tự khóa tài khoản của chính mình.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        if (target.role == "owner" or payload.role == "owner") and ctx.role != "owner":
            raise AppException(
                code="PRIVILEGE_ESCALATION_FORBIDDEN",
                message="Chỉ Chủ Doanh nghiệp (Owner) mới được chỉnh sửa vai trò Owner.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        if payload.role is not None:
            target.role = payload.role
        if payload.department is not None:
            target.department = payload.department.strip() or None
        if payload.is_active is not None:
            target.is_active = payload.is_active
        target.updated_at = datetime.now(UTC)

        await AuditService.log_event(
            db,
            action="employer.team.member_updated",
            resource_type="employer_member",
            user_id=ctx.user.id,
            resource_id=target.id,
            metadata={
                "employer_id": str(ctx.employer.id),
                "role": target.role,
                "is_active": target.is_active,
            },
        )
        await db.commit()
        return {
            "id": str(target.id),
            "role": target.role,
            "department": target.department,
            "is_active": bool(target.is_active),
        }
