from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated, Any

import jwt
from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from app.core.config import get_settings
from app.core.exceptions import AppException

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    email: str | None = None
    role: str = "authenticated"
    aal: str = "aal1"
    amr: tuple[str, ...] = ()
    mfa_verified_at: int | None = None


@lru_cache(maxsize=4)
def _get_jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url, cache_keys=True, lifespan=300)


def _extract_mfa_claims(payload: dict[str, Any]) -> tuple[str, tuple[str, ...], int | None]:
    """Extract verified Supabase MFA claims (aal, amr, latest mfa timestamp) from JWT payload."""
    raw_aal = str(payload.get("aal") or "aal1").strip().lower()
    aal = raw_aal if raw_aal in {"aal1", "aal2"} else "aal1"

    methods: list[str] = []
    mfa_ts: int | None = None
    raw_amr = payload.get("amr")
    if isinstance(raw_amr, list):
        for entry in raw_amr:
            if isinstance(entry, str) and entry.strip():
                methods.append(entry.strip().lower())
            elif isinstance(entry, dict):
                method = str(entry.get("method") or "").strip().lower()
                if method:
                    methods.append(method)
                if method in {"totp", "mfa", "webauthn", "mfa/totp"}:
                    ts_val = entry.get("timestamp")
                    if isinstance(ts_val, (int, float)):
                        ts_int = int(ts_val)
                        mfa_ts = max(mfa_ts, ts_int) if mfa_ts is not None else ts_int
    if mfa_ts is None and aal == "aal2":
        iat = payload.get("iat")
        if isinstance(iat, (int, float)):
            mfa_ts = int(iat)
    return aal, tuple(methods), mfa_ts


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    verify_prod_claims = settings.app_env == "production" and bool(settings.supabase_url.strip())
    decode_kwargs: dict[str, Any] = {}
    if verify_prod_claims:
        decode_kwargs["issuer"] = f"{settings.supabase_url.rstrip('/')}/auth/v1"
        decode_kwargs["audience"] = settings.jwt_expected_audience
        decode_kwargs["options"] = {"verify_aud": True, "verify_iss": True}
    else:
        decode_kwargs["options"] = {"verify_aud": False}

    try:
        header = jwt.get_unverified_header(token)
        alg = str(header.get("alg") or settings.jwt_algorithm)

        if alg in ("ES256", "RS256") and settings.supabase_url:
            jwks_url = f"{settings.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json"
            signing_key = _get_jwks_client(jwks_url).get_signing_key_from_jwt(token)
            payload: dict[str, Any] = jwt.decode(
                token,
                signing_key.key,
                algorithms=[alg],
                leeway=30,
                **decode_kwargs,
            )
            return payload

        payload = jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=[settings.jwt_algorithm],
            leeway=30,
            **decode_kwargs,
        )
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise AppException(
            code="TOKEN_EXPIRED",
            message="Access token has expired.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        ) from exc
    except jwt.PyJWTError as exc:
        raise AppException(
            code="INVALID_TOKEN",
            message="Invalid access token.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        ) from exc


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)] = None,
) -> AuthenticatedUser:
    if credentials is None or not credentials.credentials:
        raise AppException(
            code="UNAUTHORIZED",
            message="Authentication credentials were not provided.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    payload = decode_access_token(credentials.credentials)
    subject = payload.get("sub")
    if not isinstance(subject, str) or not subject:
        raise AppException(
            code="INVALID_TOKEN",
            message="Token missing valid subject.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    email = payload.get("email")
    aal, amr, mfa_verified_at = _extract_mfa_claims(payload)
    return AuthenticatedUser(
        user_id=subject,
        email=email if isinstance(email, str) else None,
        aal=aal,
        amr=amr,
        mfa_verified_at=mfa_verified_at,
    )
