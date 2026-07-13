from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from wanted.core.config import get_settings
from wanted.core.health import HealthCheckResult

_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def build_engine(database_url: str) -> AsyncEngine:
    return create_async_engine(database_url, pool_pre_ping=True)


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        _engine = build_engine(get_settings().database_url)
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(get_engine(), expire_on_commit=False)
    return _session_factory


async def get_session() -> AsyncIterator[AsyncSession]:
    async with get_session_factory()() as session:
        yield session


async def check_database(database_url: str | None = None) -> HealthCheckResult:
    engine = build_engine(database_url) if database_url else get_engine()
    should_dispose = database_url is not None
    try:
        async with engine.connect() as connection:
            await connection.execute(text("select 1"))
        return HealthCheckResult.ok("database", "Database connection responded.")
    except Exception as exc:  # noqa: BLE001 - readiness must report failures without raising.
        return HealthCheckResult.failed("database", str(exc))
    finally:
        if should_dispose:
            await engine.dispose()
