from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "CareerOS AI"
    app_env: str = "development"
    app_debug: bool = False
    app_version: str = "1.0.0"
    api_v1_prefix: str = "/api/v1"
    public_web_url: str = "http://localhost:3000"
    cors_origins: str = "http://localhost:3000"

    # Database
    database_url: str = (
        "postgresql+asyncpg://careeros:change_me_local_dev_password@localhost:5432/careeros"
    )

    # Redis & Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # Qdrant & Embeddings
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    embedding_model: str = "BAAI/bge-m3"
    embedding_dimension: int = 1024

    # Cloudflare R2
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = "careeros-assets"
    r2_endpoint_url: str = ""
    r2_public_base_url: str = "https://cdn.careeros.ai"

    # Supabase Auth & JWT
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_jwt_secret: str = "change_me_jwt_secret_for_local_dev_only"
    jwt_algorithm: str = "HS256"
    jwt_expected_audience: str = "authenticated"

    # Enterprise Security Hardening (Group A — P10.4 / P10.5)
    admin_mfa_required: bool = True
    admin_mfa_max_age_seconds: int = 3600
    rate_limit_billing_orders_per_hour: int = 10
    rate_limit_admin_per_minute: int = 120

    # AI Gateway Providers
    openai_api_key: str = ""
    openai_model_primary: str = "gpt-5"
    anthropic_api_key: str = ""
    anthropic_model_primary: str = "claude-sonnet-4-20250514"
    gemini_api_key: str = ""
    gemini_model_primary: str = "gemini-3.5-flash-lite"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model_classifier: str = "llama3.2:3b"
    ollama_model_general: str = "qwen2.5:7b"
    ai_user_vault_dir: str = ""
    ai_config_encryption_key: str = ""
    ai_request_timeout_seconds: float = 7.5

    # Subscription & Payments
    free_monthly_ai_quota: int = 5
    ai_quota_enforced: bool = True
    premium_price_vnd: int = 99000
    # payOS Automated VietQR Payment Gateway (Primary Production) — loaded strictly from secrets
    payos_client_id: str = ""
    payos_api_key: str = ""
    payos_checksum_key: str = ""
    payos_api_base_url: str = "https://api-merchant.payos.vn"
    payos_return_url: str = "http://localhost:3000/billing/result?provider=payos"
    payos_cancel_url: str = "http://localhost:3000/billing?cancelled=1"
    payos_gateway_id: str = "37246"
    # SePay Automated VietQR Webhook (Zero-maintenance-fee automated backup)
    sepay_api_key: str = ""
    sepay_bank_code: str = "VCB"
    sepay_account_number: str = ""
    sepay_account_name: str = ""
    # Vietcombank Manual Bank Transfer (Optional Fallback) — loaded strictly from secrets
    vcb_bank_bin: str = ""
    vcb_account_number: str = ""
    vcb_account_name: str = ""
    vcb_branch: str = ""
    vcb_order_expiry_minutes: int = 30
    vnpay_tmn_code: str = ""
    vnpay_hash_secret: str = ""
    vnpay_payment_url: str = "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html"
    vnpay_return_url: str = "http://localhost:3000/billing/result"
    momo_partner_code: str = ""
    momo_access_key: str = ""
    momo_secret_key: str = ""
    momo_endpoint: str = "https://test-payment.momo.vn/v2/gateway/api/create"
    momo_return_url: str = "http://localhost:3000/billing/result"
    momo_ipn_url: str = "http://localhost:8000/api/v1/subscription/webhook/momo"

    # Monitoring
    sentry_dsn: str = ""
    prometheus_enabled: bool = True

    # Database Backup & Disaster Recovery Vault (Zero-Plaintext Secret Hygiene)
    backup_vault_dir: str = ""
    backup_encryption_key: str = ""
    backup_r2_prefix: str = "db-backups"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_ai_quota_bypassed(self) -> bool:
        """Disable AI quota enforcement ONLY in development when AI_QUOTA_ENFORCED=false."""
        return self.app_env == "development" and not self.ai_quota_enforced


@lru_cache
def get_settings() -> Settings:
    return Settings()
