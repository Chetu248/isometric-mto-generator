"""
FastAPI application entrypoint.

Wires up CORS (so the Next.js frontend on localhost:3000 can call this
API), mounts all three required routers, and installs a top-level
exception handler as a final safety net so that even a truly unexpected
error never surfaces as a raw, unstructured 500 traceback to the client.

Run locally with:
    uvicorn app.main:app --reload --port 8000

Swagger UI is available at /docs, ReDoc at /redoc, and the raw OpenAPI
schema at /openapi.json — all provided automatically by FastAPI.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.models.response_models import ErrorResponse
from app.routers.export import router as export_router
from app.routers.extract import router as extract_router
from app.routers.health import router as health_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Upload an isometric piping drawing (PNG, JPG, or PDF) and receive a structured, "
        "validated Material Take Off, extracted via Gemini Vision. Runs in a clearly-labelled "
        "MOCK MODE with no API key configured, and never crashes on invalid or unexpected input."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(extract_router)
app.include_router(export_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Final safety net: catch any exception that slipped past router-level
    handling and convert it into a structured ErrorResponse instead of a
    raw 500 traceback. This should rarely fire in practice, since every
    router already wraps its own pipeline stages defensively.
    """
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    body = ErrorResponse(
        error_code="INTERNAL_ERROR",
        message="An unexpected error occurred. Please try again.",
    )
    return JSONResponse(status_code=500, content=body.model_dump())


@app.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    """Simple root endpoint pointing users to the interactive API docs."""
    return {
        "message": f"{settings.app_name} API is running.",
        "docs": "/docs",
        "health": "/api/health",
    }
