from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from wanted import __version__
from wanted.core.config import Settings, get_settings
from wanted.db.session import check_database
from wanted.redis.client import check_redis

router = APIRouter(tags=["system"])
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/health")
async def health(settings: SettingsDependency) -> dict[str, str]:
    return {
        "status": "ok",
        "service": "wanted-api",
        "environment": settings.app_env,
        "version": __version__,
    }


@router.get("/ready")
async def ready(settings: SettingsDependency) -> JSONResponse:
    database = await check_database(settings.database_url)
    redis = await check_redis(settings.redis_url)

    checks = {
        database.name: {"status": database.status, "detail": database.detail},
        redis.name: {"status": redis.status, "detail": redis.detail},
    }
    is_ready = all(check["status"] == "ok" for check in checks.values())
    payload = {"status": "ready" if is_ready else "not_ready", "checks": checks}

    return JSONResponse(status_code=200 if is_ready else 503, content=payload)
