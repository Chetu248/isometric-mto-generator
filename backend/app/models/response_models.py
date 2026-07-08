"""
Top-level API response schemas.

These are the exact shapes returned by the FastAPI routers and documented
in Swagger. Keeping them separate from the domain models (DrawingMetadata,
MTOItem, MTOSummary) makes the API contract explicit and easy to version.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.models.drawing_metadata import DrawingMetadata
from app.models.mto_item import MTOItem
from app.models.summary import MTOSummary


class ExtractResponse(BaseModel):
    """
    Successful response body for POST /api/extract.

    `mode` tells the frontend whether this result came from the real
    Gemini Vision API or the mock fallback, so the UI can render the
    "MOCK MODE" banner accordingly.
    """

    status: Literal["success"] = "success"
    mode: Literal["gemini", "mock"] = Field(
        ..., description="Whether this result came from Gemini Vision or the mock generator."
    )
    drawing_metadata: DrawingMetadata
    mto_items: list[MTOItem]
    summary: MTOSummary
    file_id: str = Field(..., description="UUID identifying this upload, used later for CSV export.")
    warnings: list[str] = Field(
        default_factory=list,
        description="Non-fatal issues encountered during extraction or post-processing, e.g. "
        "'Gemini response required JSON repair' or 'Derived gaskets from flange pairs'.",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "mode": "mock",
                "drawing_metadata": DrawingMetadata.Config.json_schema_extra["example"],
                "mto_items": [MTOItem.Config.json_schema_extra["example"]],
                "summary": MTOSummary.Config.json_schema_extra["example"],
                "file_id": "b3f1a2e4-1234-4a5b-9c6d-abcdef012345",
                "warnings": [],
            }
        }


class ErrorResponse(BaseModel):
    """
    Response body returned for any handled error condition.

    The app is designed so that this is the *only* kind of error payload a
    client ever sees — raw tracebacks or unhandled 500s should never reach
    the frontend, per the "never crash" requirement.
    """

    status: Literal["error"] = "error"
    error_code: str = Field(
        ...,
        description="Machine-readable error code, e.g. 'INVALID_FILE_TYPE', 'FILE_TOO_LARGE', "
        "'GEMINI_PARSE_ERROR', 'INTERNAL_ERROR'.",
    )
    message: str = Field(..., description="Human-readable explanation suitable for direct display in the UI.")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "error",
                "error_code": "INVALID_FILE_TYPE",
                "message": "Only PNG, JPG, and PDF files are supported.",
            }
        }


class HealthResponse(BaseModel):
    """Response body for GET /api/health."""

    status: Literal["ok"] = "ok"
    gemini_configured: bool = Field(
        ..., description="True if a usable Gemini API key is configured (i.e. NOT running in mock mode)."
    )
    version: str = Field(..., description="Application version string.")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "ok",
                "gemini_configured": False,
                "version": "1.0.0",
            }
        }
