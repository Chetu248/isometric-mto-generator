"""
CSV export router: GET /api/export/csv.

Serves the CSV that was generated and cached during `POST /api/extract`
for a given `file_id`. No database is involved — the file is read
directly from local storage (`EXPORTS_DIR`), keeping the "no database
required" constraint intact.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse, Response

from app.models.response_models import ErrorResponse
from app.services.csv_service import load_csv_export

logger = logging.getLogger(__name__)

router = APIRouter(tags=["export"])


def _error_response(status_code: int, error_code: str, message: str) -> JSONResponse:
    """Build a structured, schema-consistent error JSON response."""
    body = ErrorResponse(error_code=error_code, message=message)
    return JSONResponse(status_code=status_code, content=body.model_dump())


@router.get(
    "/api/export/csv",
    summary="Export a previously extracted MTO as CSV",
    description=(
        "Downloads the Material Take Off CSV generated during extraction for the given "
        "file_id. The file_id is returned by POST /api/extract."
    ),
)
def export_csv(
    file_id: str = Query(..., description="The file_id returned by a prior POST /api/extract call."),
) -> Response:
    """Serve the cached CSV export for a given file_id as a file download."""
    try:
        csv_text = load_csv_export(file_id)
    except Exception as exc:  # noqa: BLE001 - safety net; a broken export must not crash the endpoint
        logger.exception("Unexpected error loading CSV export for file_id=%s", file_id)
        return _error_response(500, "INTERNAL_ERROR", f"Failed to load CSV export: {exc}")

    if csv_text is None:
        logger.info("CSV export requested for unknown or expired file_id=%s", file_id)
        return _error_response(
            404,
            "EXPORT_NOT_FOUND",
            f"No CSV export was found for file_id '{file_id}'. It may be invalid or expired.",
        )

    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="mto_{file_id[:8]}.csv"'},
    )
