"""
Extraction router: POST /api/extract.

This is the orchestrator for the entire pipeline described in the
architecture diagram:

    Validate Upload -> PDF->Image (if required) -> Gemini Vision (or mock)
    -> Pydantic Validation -> Post Processing -> CSV Generation -> Response

Every stage is wrapped so that failures degrade gracefully (mock mode,
skipped rows, safe defaults) rather than raising — the only responses this
endpoint should ever produce are a valid `ExtractResponse` (200) or a
structured `ErrorResponse` (4xx/5xx), never a raw traceback.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse

from app.models.response_models import ErrorResponse, ExtractResponse
from app.services.csv_service import save_csv_export
from app.services.file_service import FileValidationError, validate_and_store_upload
from app.services.gemini_service import extract_mto_from_image
from app.services.mock_service import generate_mock_extraction
from app.services.pdf_service import PDFConversionError, convert_first_page_to_png
from app.services.postprocess_service import run_postprocessing

logger = logging.getLogger(__name__)

router = APIRouter(tags=["extract"])


def _error_response(status_code: int, error_code: str, message: str) -> JSONResponse:
    """Build a structured, schema-consistent error JSON response."""
    body = ErrorResponse(error_code=error_code, message=message)
    return JSONResponse(status_code=status_code, content=body.model_dump())


@router.post(
    "/api/extract",
    response_model=ExtractResponse,
    summary="Extract a Material Take Off from an isometric drawing",
    description=(
        "Accepts a PNG, JPG, or PDF isometric piping drawing, runs it through Gemini Vision "
        "(or a mock generator if no API key is configured), validates and normalizes the "
        "result, and returns a structured Material Take Off."
    ),
)
async def extract_mto(file: UploadFile = File(..., description="Isometric drawing: PNG, JPG, or PDF.")) -> JSONResponse:
    """Run the full upload -> extraction -> post-processing -> CSV pipeline."""
    warnings: list[str] = []

    # Stage 1: Validate upload and persist to local storage.
    try:
        stored = await validate_and_store_upload(file)
    except FileValidationError as exc:
        logger.info("Upload rejected: %s (%s)", exc.message, exc.error_code)
        status_code = 413 if exc.error_code == "FILE_TOO_LARGE" else 400
        return _error_response(status_code, exc.error_code, exc.message)
    except Exception as exc:  # noqa: BLE001 - safety net for truly unexpected upload errors
        logger.exception("Unexpected error validating upload")
        return _error_response(500, "INTERNAL_ERROR", f"Failed to process upload: {exc}")

    warnings.extend(stored.warnings)

    # Stage 2: Convert PDF to image if required; otherwise read the image bytes directly.
    try:
        if stored.is_pdf:
            image_bytes = convert_first_page_to_png(stored.stored_path)
        else:
            image_bytes = stored.stored_path.read_bytes()
    except PDFConversionError as exc:
        # A corrupt/unreadable PDF should not crash the app — degrade to mock mode
        # so the user still gets a complete, clearly-labelled result.
        logger.warning("PDF conversion failed for file_id=%s: %s", stored.file_id, exc.message)
        warnings.append(f"Could not render the uploaded PDF ({exc.message}); returning a mock MTO instead.")
        image_bytes = None
    except Exception as exc:  # noqa: BLE001 - safety net for unexpected read/conversion errors
        logger.exception("Unexpected error reading/converting upload")
        warnings.append(f"Unexpected error reading the uploaded file ({exc}); returning a mock MTO instead.")
        image_bytes = None

    # Stage 3: Extraction (Gemini Vision, or mock if unavailable/unconfigured/failed above).
    if image_bytes is not None:
        extraction = extract_mto_from_image(
            image_bytes=image_bytes,
            file_id=stored.file_id,
            is_pdf_converted=stored.is_pdf,
        )
        raw_data = extraction.raw_data
        mode = extraction.mode
        warnings.extend(extraction.warnings)
    else:
        # PDF conversion or file read already failed above; force mock mode
        # directly rather than calling Gemini with no image data.
        raw_data = generate_mock_extraction(stored.file_id)
        mode = "mock"

    # Stage 4 + 5: Pydantic validation and post-processing (normalization,
    # gasket/bolt-set derivation, summary computation).
    try:
        result = run_postprocessing(raw_data)
    except Exception as exc:  # noqa: BLE001 - post-processing must never crash the endpoint
        logger.exception("Post-processing failed unexpectedly for file_id=%s", stored.file_id)
        return _error_response(
            500,
            "INTERNAL_ERROR",
            f"Failed to process extraction results: {exc}",
        )

    warnings.extend(result.warnings)

    # Stage 6: CSV generation, cached for later export.
    try:
        save_csv_export(stored.file_id, result.drawing_metadata, result.mto_items, result.summary)
    except Exception as exc:  # noqa: BLE001 - CSV caching failure should not block the JSON response
        logger.warning("Failed to cache CSV export for file_id=%s: %s", stored.file_id, exc)
        warnings.append("CSV export could not be pre-generated; it will be regenerated on download if possible.")

    response = ExtractResponse(
        status="success",
        mode=mode,
        drawing_metadata=result.drawing_metadata,
        mto_items=result.mto_items,
        summary=result.summary,
        file_id=stored.file_id,
        warnings=warnings,
    )

    return JSONResponse(status_code=200, content=response.model_dump())
