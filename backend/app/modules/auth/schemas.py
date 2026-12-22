import re
import uuid
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.modules.profile.taxonomy import derive_legacy_user_class, validate_taxonomy_codes

_EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


class UserClass(StrEnum):
    IT_SUPPORT = "it_support"
    OT_ENGINEER = "ot_engineer"
    DATA_ANALYST = "data_analyst"
    ENGINEER = "engineer"
    IT_MANAGER = "it_manager"
    EMPLOYER = "employer"


def coerce_user_class(raw: str | None) -> UserClass:
    """Safely map persisted user_class strings (including legacy aliases) to UserClass."""
    normalized = (raw or "").strip().lower()
    if normalized == "manager":
        return UserClass.EMPLOYER
    try:
        return UserClass(normalized)
    except ValueError:
        return UserClass.ENGINEER


def _validate_email_address(value: str) -> str:
    normalized = value.strip().lower()
    if not _EMAIL_REGEX.match(normalized):
        raise ValueError("Invalid email address format.")
    return normalized


def _validate_strong_password(value: str) -> str:
    if len(value) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if not any(ch.isupper() for ch in value):
        raise ValueError("Password must include at least one uppercase letter.")
    if not any(ch.islower() for ch in value):
        raise ValueError("Password must include at least one lowercase letter.")
    if not any(ch.isdigit() for ch in value):
        raise ValueError("Password must include at least one digit.")
    return value


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=150)
    user_class: UserClass | None = None
    career_goal_intent: str | None = Field(
        default=None,
        pattern=r"^(find_job|grow_current|switch_career|exploring)$",
    )
    industry_group_code: str | None = Field(default=None, max_length=64)
    industry_sector_code: str | None = Field(default=None, max_length=64)
    specialization_code: str | None = Field(default=None, max_length=64)
    referral_code: str | None = Field(default=None, max_length=32)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _validate_email_address(v)

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        return _validate_strong_password(v)

    @field_validator("full_name")
    @classmethod
    def check_full_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return cleaned

    @model_validator(mode="after")
    def check_taxonomy_and_user_class(self) -> "RegisterRequest":
        group_code, sector_code, spec_code = validate_taxonomy_codes(
            self.industry_group_code,
            self.industry_sector_code,
            self.specialization_code,
        )
        self.industry_group_code = group_code
        self.industry_sector_code = sector_code
        self.specialization_code = spec_code
        if self.user_class is None:
            self.user_class = UserClass(
                derive_legacy_user_class(group_code, sector_code, spec_code)
            )
        return self


class RegisterResponse(BaseModel):
    user_id: uuid.UUID
    email: str
    email_verified: bool
    message: str
    industry_group_code: str | None = None
    industry_sector_code: str | None = None
    specialization_code: str | None = None


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _validate_email_address(v)


class AuthUserSummary(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    user_class: UserClass
    plan: str
    industry_group_code: str | None = None
    industry_sector_code: str | None = None
    specialization_code: str | None = None


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: AuthUserSummary


class RefreshRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    refresh_token: str | None = Field(default=None, min_length=1)


class RefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class LogoutRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    refresh_token: str | None = None


class LogoutResponse(BaseModel):
    logged_out: bool


class VerifyEmailRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., max_length=255)
    token: str | None = Field(default=None, min_length=1)
    action: str = Field(default="verify", pattern="^(verify|resend)$")

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _validate_email_address(v)


class VerifyEmailResponse(BaseModel):
    email: str
    email_verified: bool
    message: str


class ForgotPasswordRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., max_length=255)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _validate_email_address(v)


class ForgotPasswordResponse(BaseModel):
    message: str


class ResetPasswordRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    access_token: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def check_password(cls, v: str) -> str:
        return _validate_strong_password(v)


class ResetPasswordResponse(BaseModel):
    password_reset: bool
    message: str
