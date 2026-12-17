"""CareerOS AI v1.2 — Production Go-Live Pre-Flight Environment Validator.

Usage:
    python infra/scripts/preflight_prod.py --env-file .env
"""

import argparse
import sys
from pathlib import Path

PLACEHOLDER_MARKERS = (
    "replace_with",
    "change_me",
    "<account_id>",
    "<project_ref>",
    "example",
)


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip().strip('"').strip("'")
    return values


def is_placeholder(val: str) -> bool:
    low = val.strip().lower()
    if not low:
        return True
    return any(m in low for m in PLACEHOLDER_MARKERS)


def validate_prod_env(env: dict[str, str]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if env.get("APP_ENV") != "production":
        errors.append("APP_ENV must be 'production'.")
    if env.get("APP_DEBUG", "").lower() != "false":
        errors.append("APP_DEBUG must be 'false' in production.")
    if env.get("AI_QUOTA_ENFORCED", "true").lower() != "true":
        errors.append("AI_QUOTA_ENFORCED must be 'true' in production.")
    if env.get("ADMIN_MFA_REQUIRED", "true").lower() != "true":
        errors.append("ADMIN_MFA_REQUIRED must be 'true' in production.")
    jwt_alg = env.get("JWT_ALGORITHM", "HS256").upper()
    if jwt_alg not in {"ES256", "RS256", "HS256"}:
        errors.append(f"JWT_ALGORITHM '{jwt_alg}' is not a supported algorithm.")

    for url_key in ("PUBLIC_WEB_URL", "NEXT_PUBLIC_API_BASE_URL", "NEXT_PUBLIC_APP_URL"):
        val = env.get(url_key, "")
        if not val.startswith("https://") or "localhost" in val or "127.0.0.1" in val:
            errors.append(f"{url_key} must be a public HTTPS URL (no localhost).")

    cors = env.get("CORS_ORIGINS", "")
    if not cors or "localhost" in cors or "*" in cors:
        errors.append("CORS_ORIGINS must list explicit production HTTPS origins (no localhost/*).")

    required_secrets = (
        "DATABASE_URL",
        "POSTGRES_PASSWORD",
        "REDIS_PASSWORD",
        "REDIS_URL",
        "CELERY_BROKER_URL",
        "SUPABASE_URL",
        "SUPABASE_ANON_KEY",
        "SUPABASE_JWT_SECRET",
        "R2_ACCOUNT_ID",
        "R2_ACCESS_KEY_ID",
        "R2_SECRET_ACCESS_KEY",
        "R2_ENDPOINT_URL",
        "PAYOS_CLIENT_ID",
        "PAYOS_API_KEY",
        "PAYOS_CHECKSUM_KEY",
        "BOOTSTRAP_SUPER_ADMIN_EMAIL",
        "GRAFANA_ADMIN_PASSWORD",
        "BACKUP_ENCRYPTION_KEY",
    )
    for key in required_secrets:
        if is_placeholder(env.get(key, "")):
            errors.append(f"{key} is missing or still uses a placeholder value.")

    ai_keys = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY")
    if not any(not is_placeholder(env.get(k, "")) for k in ai_keys):
        errors.append("At least one AI provider key (OPENAI/ANTHROPIC/GEMINI) must be configured.")

    if is_placeholder(env.get("SENTRY_DSN", "")):
        warnings.append("SENTRY_DSN is empty — production error alerting will be disabled.")
    if is_placeholder(env.get("VCB_ACCOUNT_NUMBER", "")):
        warnings.append("VCB_ACCOUNT_NUMBER is empty — manual Vietcombank fallback disabled (payOS active).")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate CareerOS AI v1.2 Production .env")
    parser.add_argument("--env-file", required=True, help="Path to production .env file")
    args = parser.parse_args()

    path = Path(args.env_file)
    if not path.exists():
        print(f"[FAIL] File not found: {path}")
        return 2

    env = parse_env_file(path)
    errors, warnings = validate_prod_env(env)

    print(f"=== CareerOS AI v1.2 Production Pre-Flight Check ({path}) ===")
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[FAIL] {e}")

    if errors:
        print(f"\nResult: FAILED ({len(errors)} blocking issue(s), {len(warnings)} warning(s)).")
        return 1

    print(f"\nResult: PASSED (0 blocking issues, {len(warnings)} warning(s)). Ready for Go-Live.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
