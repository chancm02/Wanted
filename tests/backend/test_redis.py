from __future__ import annotations

from wanted.redis.client import check_redis


class FakeRedis:
    async def ping(self) -> bool:
        return True

    async def aclose(self) -> None:
        return None


async def test_redis_connectivity_check(monkeypatch) -> None:
    monkeypatch.setattr("wanted.redis.client.redis_from_url", lambda *_args, **_kwargs: FakeRedis())

    result = await check_redis("redis://example.test/0")

    assert result.name == "redis"
    assert result.status == "ok"
