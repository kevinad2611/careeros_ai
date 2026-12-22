from collections.abc import Awaitable, Callable
from uuid import uuid4

import sentry_sdk
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from prometheus_fastapi_instrumentator import Instrumentator

from app.core.config import get_settings
from app.core.database import async_session_factory
from app.core.exceptions import build_success_envelope, register_exception_handlers
from app.core.metrics import DEPENDENCY_UP
from app.core.storage import LOCAL_STORAGE_DIR
from app.modules.admin.router import router as admin_router
from app.modules.ai_gateway.api_router import router as ai_gateway_router
from app.modules.analytics.router import router as analytics_router
from app.modules.auth.router import router as auth_router
from app.modules.billing.router import router as billing_router
from app.modules.career.router import router as career_router
from app.modules.career_domain.router import router as career_domain_router
from app.modules.catalog.router import router as catalog_router
from app.modules.employer.router import router as employer_router
from app.modules.i18n.router import router as i18n_router
from app.modules.interview.router import router as interview_router
from app.modules.learning.router import router as learning_router
from app.modules.linkedin.router import router as linkedin_router
from app.modules.location.router import router as location_router
from app.modules.portfolio.router import router as portfolio_router
from app.modules.profile.router import router as profile_router
from app.modules.referral.router import router as referral_router
from app.modules.resume.router import router as resume_router
from app.modules.salary.router import router as salary_router
from app.modules.subscription.router import router as subscription_router
from app.modules.taxonomy.router import router as taxonomy_router
from app.modules.worker_dossier.router import router as worker_dossier_router


def create_app() -> FastAPI:
    settings = get_settings()

    if settings.sentry_dsn:
        sentry_sdk.init(
            dsn=settings.sentry_dsn,
            environment=settings.app_env,
            traces_sample_rate=0.2,
            send_default_pii=False,
        )

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs" if settings.app_env != "production" else None,
        redoc_url="/redoc" if settings.app_env != "production" else None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )

    @app.middleware("http")
    async def request_context_and_security_headers(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    register_exception_handlers(app)

    if settings.prometheus_enabled:
        Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)

    app.include_router(auth_router, prefix=settings.api_v1_prefix)
    app.include_router(profile_router, prefix=settings.api_v1_prefix)
    app.include_router(resume_router, prefix=settings.api_v1_prefix)
    app.include_router(career_router, prefix=settings.api_v1_prefix)
    app.include_router(portfolio_router, prefix=settings.api_v1_prefix)
    app.include_router(subscription_router, prefix=settings.api_v1_prefix)
    app.include_router(interview_router, prefix=settings.api_v1_prefix)
    app.include_router(salary_router, prefix=settings.api_v1_prefix)
    app.include_router(linkedin_router, prefix=settings.api_v1_prefix)
    app.include_router(location_router, prefix=settings.api_v1_prefix)
    app.include_router(analytics_router, prefix=settings.api_v1_prefix)
    app.include_router(learning_router, prefix=settings.api_v1_prefix)
    app.include_router(referral_router, prefix=settings.api_v1_prefix)
    app.include_router(admin_router, prefix=settings.api_v1_prefix)
    app.include_router(ai_gateway_router, prefix=settings.api_v1_prefix)
    app.include_router(catalog_router, prefix=settings.api_v1_prefix)
    app.include_router(billing_router, prefix=settings.api_v1_prefix)
    app.include_router(i18n_router, prefix=settings.api_v1_prefix)
    app.include_router(taxonomy_router, prefix=settings.api_v1_prefix)
    app.include_router(career_domain_router, prefix=settings.api_v1_prefix)
    app.include_router(worker_dossier_router, prefix=settings.api_v1_prefix)
    app.include_router(employer_router, prefix=settings.api_v1_prefix)

    if settings.app_env == "development":
        LOCAL_STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        app.mount(
            f"{settings.api_v1_prefix}/local-assets",
            StaticFiles(directory=str(LOCAL_STORAGE_DIR)),
            name="local-assets",
        )

    @app.get(f"{settings.api_v1_prefix}/health", tags=["System"])
    async def health_check(request: Request) -> dict[str, object]:
        return build_success_envelope(
            data={
                "status": "ok",
                "service": "careeros-api",
                "version": settings.app_version,
                "environment": settings.app_env,
            },
            request_id=request.state.request_id,
        )

    @app.get(f"{settings.api_v1_prefix}/health/dependencies", tags=["System"])
    async def dependencies_health_check(request: Request, response: Response) -> dict[str, object]:
        """Read-only deep health probe for PostgreSQL & Redis (updates Prometheus gauges)."""
        from redis.asyncio import Redis
        from sqlalchemy import text

        db_ok = False
        redis_ok = False

        try:
            async with async_session_factory() as db:
                await db.execute(text("SELECT 1"))
            db_ok = True
        except Exception:
            db_ok = False

        try:
            client = Redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
            try:
                redis_ok = bool(await client.ping())
            finally:
                await client.aclose()
        except Exception:
            redis_ok = False

        DEPENDENCY_UP.labels(dependency="database").set(1 if db_ok else 0)
        DEPENDENCY_UP.labels(dependency="redis").set(1 if redis_ok else 0)

        overall = "ok" if (db_ok and redis_ok) else "degraded"
        if not db_ok:
            response.status_code = 503

        return build_success_envelope(
            data={
                "status": overall,
                "dependencies": {
                    "database": "up" if db_ok else "down",
                    "redis": "up" if redis_ok else "down",
                },
            },
            request_id=request.state.request_id,
        )

    return app


app = create_app()
