import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context
from app.core.config import get_settings
from app.core.database import Base, normalize_async_database_url

# Import all modular monolith models to register all tables on Base.metadata
from app.modules.admin import models as admin_models  # noqa: F401
from app.modules.ai_gateway import models as ai_gateway_models  # noqa: F401
from app.modules.analytics import models as analytics_models  # noqa: F401
from app.modules.audit import models as audit_models  # noqa: F401
from app.modules.auth import models as auth_models  # noqa: F401
from app.modules.billing import models as billing_models  # noqa: F401
from app.modules.career import models as career_models  # noqa: F401
from app.modules.career_domain import models as career_domain_models  # noqa: F401
from app.modules.catalog import models as catalog_models  # noqa: F401
from app.modules.employer import models as employer_models  # noqa: F401
from app.modules.i18n import models as i18n_models  # noqa: F401
from app.modules.interview import models as interview_models  # noqa: F401
from app.modules.learning import models as learning_models  # noqa: F401
from app.modules.linkedin import models as linkedin_models  # noqa: F401
from app.modules.location import models as location_models  # noqa: F401
from app.modules.portfolio import models as portfolio_models  # noqa: F401
from app.modules.profile import models as profile_models  # noqa: F401
from app.modules.referral import models as referral_models  # noqa: F401
from app.modules.resume import models as resume_models  # noqa: F401
from app.modules.salary import models as salary_models  # noqa: F401
from app.modules.subscription import models as subscription_models  # noqa: F401
from app.modules.taxonomy import models as taxonomy_models  # noqa: F401
from app.modules.worker_dossier import models as worker_dossier_models  # noqa: F401

config = context.config
settings = get_settings()

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

_normalized_db_url, _db_connect_args = normalize_async_database_url(settings.database_url)
config.set_main_option("sqlalchemy.url", _normalized_db_url.replace("%", "%%"))
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        connect_args=_db_connect_args,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
