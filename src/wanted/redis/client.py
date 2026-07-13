from __future__ import annotations

from redis.asyncio import Redis
from redis.asyncio import from_url as redis_from_url

from wanted.core.config import get_settings
from wanted.core.health import HealthCheckResult

_redis: Redis | None = None


def get_redis_client() -> Redis:
    global _redis
    if _redis is None:
        _redis = redis_from_url(get_settings().redis_url, decode_responses=True)
    return _redis


async def check_redis(redis_url: str | None = None) -> HealthCheckResult:
    client = redis_from_url(redis_url, decode_responses=True) if redis_url else get_redis_client()
    should_close = redis_url is not None
    try:
        await client.ping()
        return HealthCheckResult.ok("redis", "Redis connection responded.")
    except Exception as exc:  # noqa: BLE001 - readiness must report failures without raising.
        return HealthCheckResult.failed("redis", str(exc))
    finally:
        if should_close:
            await client.aclose()
