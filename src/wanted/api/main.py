from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from wanted import __version__
from wanted.api.middleware import RequestIdMiddleware, SecurityHeadersMiddleware
from wanted.api.routes import (
    categories,
    demand,
    expansion,
    foundation,
    health,
    hunts,
    identity,
    monetization,
    operations,
    production,
    providers,
    rewards,
    status,
    wants,
)
from wanted.core.config import Settings, get_settings
from wanted.core.errors import AppError
from wanted.core.logging import configure_logging
from wanted.core.request_context import get_request_id


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or get_settings()
    configure_logging(active_settings.log_level)

    app = FastAPI(
        title="Wanted API",
        version=__version__,
        description="Foundation API for the Wanted human-powered demand network.",
    )

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RequestIdMiddleware)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=active_settings.api_trusted_hosts)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.api_cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(Exception, unexpected_error_handler)

    app.include_router(health.router)
    app.include_router(identity.router, prefix="/api/v1")
    app.include_router(categories.router, prefix="/api/v1")
    app.include_router(wants.router, prefix="/api/v1")
    app.include_router(hunts.router, prefix="/api/v1")
    app.include_router(providers.router, prefix="/api/v1")
    app.include_router(demand.router, prefix="/api/v1")
    app.include_router(expansion.router, prefix="/api/v1")
    app.include_router(rewards.router, prefix="/api/v1")
    app.include_router(monetization.router, prefix="/api/v1")
    app.include_router(operations.router, prefix="/api/v1")
    app.include_router(production.router, prefix="/api/v1")
    app.include_router(foundation.router, prefix="/api/v1")
    app.include_router(status.router, prefix="/api/v1")

    return app


async def app_error_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, AppError):
        return await unexpected_error_handler(request, exc)

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {"code": exc.code, "message": exc.message},
            "request_id": get_request_id(),
        },
    )


async def unexpected_error_handler(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "error": {"code": "internal_server_error", "message": "An unexpected error occurred."},
            "request_id": get_request_id(),
        },
    )


app = create_app()
