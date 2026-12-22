import contextlib
import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.modules.audit.service import AuditService
from app.modules.auth.models import User
from app.modules.auth.schemas import (
    AuthUserSummary,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    RefreshResponse,
    RegisterRequest,
    RegisterResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
    UserClass,
    VerifyEmailRequest,
    VerifyEmailResponse,
    coerce_user_class,
)
from app.modules.auth.supabase_client import SupabaseAuthClient
from app.modules.profile.service import ProfileService
from app.modules.subscription.service import SubscriptionService


class AuthService:
    """SF-01 Authentication service orchestrating Supabase Auth, Users, Profile & Subscription."""

    def __init__(self, supabase_client: SupabaseAuthClient | None = None) -> None:
        self._supabase = supabase_client or SupabaseAuthClient()

    async def register(
        self,
        db: AsyncSession,
        payload: RegisterRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> RegisterResponse:
        existing_user = await db.scalar(select(User).where(User.email == payload.email))
        if existing_user is not None:
            raise AppException(
                code="EMAIL_ALREADY_EXISTS",
                message="An account with this email already exists.",
                status_code=status.HTTP_409_CONFLICT,
            )

        resolved_user_class = payload.user_class or UserClass.ENGINEER
        signup_res = await self._supabase.signup(
            email=payload.email,
            password=payload.password,
            full_name=payload.full_name,
            user_class=resolved_user_class.value,
            industry_group_code=payload.industry_group_code,
            industry_sector_code=payload.industry_sector_code,
            specialization_code=payload.specialization_code,
        )

        user = User(
            id=uuid.uuid4(),
            supabase_uid=uuid.UUID(signup_res.supabase_uid),
            email=payload.email,
            full_name=payload.full_name,
            user_class=resolved_user_class.value,
            email_verified=signup_res.email_verified,
        )
        db.add(user)
        await db.flush()

        await ProfileService.initialize_empty_profile(
            db,
            user.id,
            industry_group_code=payload.industry_group_code,
            industry_sector_code=payload.industry_sector_code,
            specialization_code=payload.specialization_code,
            career_goal_intent=payload.career_goal_intent,
        )
        await SubscriptionService.initialize_free_subscription(db, user.id)
        if payload.referral_code and payload.referral_code.strip():
            from app.modules.referral.service import ReferralService

            with contextlib.suppress(AppException):
                # Invalid/expired referral code must never block user signup
                await ReferralService.apply_referral_code(
                    db, user, payload.referral_code, commit=False
                )
        await AuditService.log_event(
            db,
            action="auth.register",
            resource_type="user",
            user_id=user.id,
            resource_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={
                "user_class": resolved_user_class.value,
                "industry_group_code": payload.industry_group_code,
                "industry_sector_code": payload.industry_sector_code,
                "specialization_code": payload.specialization_code,
            },
        )
        await db.commit()

        return RegisterResponse(
            user_id=user.id,
            email=user.email,
            email_verified=user.email_verified,
            message="Verification email sent. Please check your inbox to activate your account.",
            industry_group_code=payload.industry_group_code,
            industry_sector_code=payload.industry_sector_code,
            specialization_code=payload.specialization_code,
        )

    async def login(
        self,
        db: AsyncSession,
        payload: LoginRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> LoginResponse:
        session = await self._supabase.login(email=payload.email, password=payload.password)

        user = await db.scalar(select(User).where(User.email == payload.email))
        if user is None:
            raise AppException(
                code="INVALID_CREDENTIALS",
                message="Invalid email or password.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )
        if not user.is_active or user.deleted_at is not None:
            raise AppException(
                code="ACCOUNT_DISABLED",
                message="This account is currently disabled.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        user.last_login_at = datetime.now(UTC)
        if session.email_verified and not user.email_verified:
            user.email_verified = True

        plan = await SubscriptionService.get_user_plan(db, user.id)
        group_code, sector_code, spec_code = await ProfileService.get_user_taxonomy(db, user.id)
        await AuditService.log_event(
            db,
            action="auth.login",
            resource_type="user",
            user_id=user.id,
            resource_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata={"plan": plan},
        )
        await db.commit()

        return LoginResponse(
            access_token=session.access_token,
            refresh_token=session.refresh_token,
            expires_in=session.expires_in,
            user=AuthUserSummary(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                user_class=coerce_user_class(user.user_class),
                plan=plan,
                industry_group_code=group_code,
                industry_sector_code=sector_code,
                specialization_code=spec_code,
            ),
        )

    async def refresh(self, *, refresh_token: str | None) -> RefreshResponse:
        if not refresh_token:
            raise AppException(
                code="MISSING_REFRESH_TOKEN",
                message="Refresh token is required.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )
        session = await self._supabase.refresh(refresh_token=refresh_token)
        return RefreshResponse(
            access_token=session.access_token,
            refresh_token=session.refresh_token,
            expires_in=session.expires_in,
        )

    async def logout(
        self,
        db: AsyncSession,
        *,
        access_token: str,
        supabase_uid: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> LogoutResponse:
        await self._supabase.logout(access_token=access_token)

        user_id: uuid.UUID | None = None
        try:
            uid = uuid.UUID(supabase_uid)
            user = await db.scalar(select(User).where(User.supabase_uid == uid))
            if user is not None:
                user_id = user.id
        except ValueError:
            user_id = None

        await AuditService.log_event(
            db,
            action="auth.logout",
            resource_type="user",
            user_id=user_id,
            resource_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return LogoutResponse(logged_out=True)

    async def verify_email(
        self,
        db: AsyncSession,
        payload: VerifyEmailRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> VerifyEmailResponse:
        if payload.action == "resend":
            await self._supabase.resend_verification(email=payload.email)
            return VerifyEmailResponse(
                email=payload.email,
                email_verified=False,
                message="Verification email resent. Please check your inbox.",
            )

        if not payload.token:
            raise AppException(
                code="MISSING_VERIFICATION_TOKEN",
                message="Verification token is required.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        await self._supabase.verify_email(email=payload.email, token=payload.token)
        user = await db.scalar(select(User).where(User.email == payload.email))
        if user is not None:
            user.email_verified = True
            await AuditService.log_event(
                db,
                action="auth.verify_email",
                resource_type="user",
                user_id=user.id,
                resource_id=user.id,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            await db.commit()

        return VerifyEmailResponse(
            email=payload.email,
            email_verified=True,
            message="Email verified successfully. You can now sign in.",
        )

    async def forgot_password(
        self,
        db: AsyncSession,
        payload: ForgotPasswordRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ForgotPasswordResponse:
        settings = get_settings()
        redirect_to = f"{settings.public_web_url.rstrip('/')}/forgot-password"
        await self._supabase.send_password_recovery(
            email=payload.email,
            redirect_to=redirect_to,
        )
        user = await db.scalar(select(User).where(User.email == payload.email))
        await AuditService.log_event(
            db,
            action="auth.forgot_password",
            resource_type="user",
            user_id=user.id if user else None,
            resource_id=user.id if user else None,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return ForgotPasswordResponse(
            message=("If an account exists for this email, a password reset link has been sent.")
        )

    async def reset_password(
        self,
        db: AsyncSession,
        payload: ResetPasswordRequest,
        *,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> ResetPasswordResponse:
        await self._supabase.reset_password(
            access_token=payload.access_token,
            new_password=payload.new_password,
        )
        await AuditService.log_event(
            db,
            action="auth.reset_password",
            resource_type="user",
            ip_address=ip_address,
            user_agent=user_agent,
        )
        await db.commit()
        return ResetPasswordResponse(
            password_reset=True,
            message="Password updated successfully. You can now sign in with your new password.",
        )

    @staticmethod
    async def get_user_by_supabase_uid(db: AsyncSession, supabase_uid: str) -> User:
        try:
            uid = uuid.UUID(supabase_uid)
        except ValueError as exc:
            raise AppException(
                code="INVALID_TOKEN",
                message="Invalid user subject in authentication token.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            ) from exc

        user = await db.scalar(
            select(User).where(User.supabase_uid == uid, User.deleted_at.is_(None))
        )
        if user is None:
            user = await db.scalar(select(User).where(User.id == uid, User.deleted_at.is_(None)))
        if user is None or not user.is_active:
            raise AppException(
                code="USER_NOT_FOUND",
                message="Authenticated user account was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return user

    @staticmethod
    async def update_user_identity(
        db: AsyncSession,
        *,
        user: User,
        full_name: str,
        user_class: UserClass,
    ) -> User:
        user.full_name = full_name
        user.user_class = user_class.value
        await db.flush()
        return user
