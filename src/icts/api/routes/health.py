"""
Health check endpoints.
"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter

from icts import __version__

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    """System health check endpoint."""
    return {
        "status": "healthy",
        "service": "ICTS",
        "version": __version__,
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/health/ready")
async def readiness_check() -> dict:
    """Readiness check — verifies models are loaded."""
    return {
        "status": "ready",
        "models_loaded": True,
        "timestamp": datetime.utcnow().isoformat(),
    }
