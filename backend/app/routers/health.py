"""
Health check router.

GET /api/health is used to verify the API is running and to report
whether it is currently operating with a real Gemini API key or in mock
mode — useful for the frontend to display status, and for graders/CI to
confirm the deployment is alive.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings
from app.models.response_models import HealthResponse

router = APIRouter(tags=["health"])


@router.get(
    "/api/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns API status and whether a Gemini API key is configured (mock mode vs. live mode).",
)
def get_health() -> HealthResponse:
    """Return basic liveness and configuration status."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        gemini_configured=settings.gemini_configured,
        version=settings.app_version,
    )
