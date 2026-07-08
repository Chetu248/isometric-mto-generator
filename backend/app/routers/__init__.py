"""
Routers package: thin FastAPI controllers.

Each router file corresponds to one required endpoint:
    health.py   -> GET /api/health
    extract.py  -> POST /api/extract
    export.py   -> GET /api/export/csv

Routers contain no business logic — they parse the request, call into
`app.services`, and return a Pydantic response model or a structured
error via `ErrorResponse`.
"""

from app.routers.export import router as export_router
from app.routers.extract import router as extract_router
from app.routers.health import router as health_router

__all__ = ["export_router", "extract_router", "health_router"]
