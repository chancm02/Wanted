from __future__ import annotations

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from wanted.core.config import get_settings
from wanted.db import models  # noqa: F401
from wanted.db.base import Base
from wanted.domains.admin import models as admin_models  # noqa: F401
from wanted.domains.analytics import models as analytics_models  # noqa: F401
from wanted.domains.bounties import models as bounty_models  # noqa: F401
from wanted.domains.categories import models as category_models  # noqa: F401
from wanted.domains.demand import models as demand_models  # noqa: F401
from wanted.domains.economics import models as economics_models  # noqa: F401
from wanted.domains.expansion import models as expansion_models  # noqa: F401
from wanted.domains.hunts import models as hunt_models  # noqa: F401
from wanted.domains.identity import models as identity_models  # noqa: F401
from wanted.domains.ledger import models as ledger_models  # noqa: F401
from wanted.domains.matches import models as match_models  # noqa: F401
from wanted.domains.messaging import models as messaging_models  # noqa: F401
from wanted.domains.moderation import models as moderation_models  # noqa: F401
from wanted.domains.monetization import models as monetization_models  # noqa: F401
from wanted.domains.notifications import models as notification_models  # noqa: F401
from wanted.domains.offers import models as offer_models  # noqa: F401
from wanted.domains.outcomes import models as outcome_models  # noqa: F401
from wanted.domains.providers import models as provider_models  # noqa: F401
from wanted.domains.reputation import models as reputation_models  # noqa: F401
from wanted.domains.requirements import models as requirement_models  # noqa: F401
from wanted.domains.wants import models as want_models  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", get_settings().database_url)
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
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
