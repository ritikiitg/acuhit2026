"""
FastAPI Application Factory — Create and configure the ICTS API.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from icts import __version__
from icts.api.routes.health import router as health_router
from icts.api.routes.predictions import router as predictions_router
from icts.config import get_settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="ICTS — Intelligent Clinical Trajectory System",
        description=(
            "REST API for ICU patient trajectory analysis, organ reserve scoring, "
            "clinical contradiction detection, and outcome predictions."
        ),
        version=__version__,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    app.include_router(health_router, prefix="/api/v1", tags=["Health"])
    app.include_router(predictions_router, prefix="/api/v1", tags=["Predictions"])

    @app.on_event("startup")
    async def startup() -> None:
        settings.ensure_directories()

    return app
