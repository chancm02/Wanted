from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from wanted import __version__
from wanted.core.config import Settings, get_settings

router = APIRouter(tags=["system"])
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/status")
async def status(settings: SettingsDependency) -> dict[str, str]:
    return {
        "status": "ok",
        "service": "wanted-api",
        "api_version": "v1",
        "environment": settings.app_env,
        "version": __version__,
    }
