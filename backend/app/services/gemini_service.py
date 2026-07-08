"""
Gemini Vision extraction service.

This is the only module that talks to the Gemini API. It is designed
around a single hard rule: **no exception from this module, or from the
Gemini SDK/network/parsing, should ever propagate up as a crash**. Any
failure — missing API key, network error, timeout, quota exhaustion,
malformed JSON response — results in a clean fallback to
`mock_service.generate_mock_extraction`, with the reason recorded as a
warning for transparency in the API response.

Uses the current `google-genai` SDK (the successor to the deprecated
`google-generativeai` package).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from google import genai
from google.genai import types

from app.config import get_settings
from app.prompts import build_extraction_prompt
from app.services.mock_service import generate_mock_extraction
from app.utils.json_utils import JSONExtractionError, extract_json

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ExtractionResult:
    """
    Outcome of the extraction stage, regardless of whether it came from
    Gemini or the mock fallback.

    `mode` is surfaced directly in `ExtractResponse.mode` so the frontend
    can render the MOCK MODE banner appropriately.
    """

    raw_data: dict[str, Any]
    mode: str  # "gemini" | "mock"
    warnings: list[str] = field(default_factory=list)


def extract_mto_from_image(
    image_bytes: bytes,
    file_id: str,
    is_pdf_converted: bool = False,
) -> ExtractionResult:
    """
    Extract structured MTO data from a drawing image, using Gemini Vision
    if configured, or the mock generator otherwise.

    This function never raises. On any failure it logs the issue and
    returns a mock-mode `ExtractionResult` with a descriptive warning so
    the pipeline can continue uninterrupted.

    Args:
        image_bytes: Raw image bytes (PNG) to send to Gemini. PDF uploads
            are converted to PNG upstream by `pdf_service` before reaching
            this function.
        file_id: UUID of the upload, used to seed mock-mode variation and
            for log correlation.
        is_pdf_converted: Informational only — whether these bytes
            originated from a PDF page render rather than a direct image
            upload.

    Returns:
        ExtractionResult: raw extraction dict plus mode and any warnings.
    """
    settings = get_settings()

    if not settings.gemini_configured:
        logger.info("Gemini API key not configured; using mock extraction for file_id=%s", file_id)
        return ExtractionResult(
            raw_data=generate_mock_extraction(file_id),
            mode="mock",
            warnings=["No Gemini API key configured — returning a mock MTO for demonstration purposes."],
        )

    try:
        client = genai.Client(api_key=settings.gemini_api_key)
        prompt = build_extraction_prompt()

        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
                prompt,
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2,
                http_options=types.HttpOptions(timeout=settings.gemini_timeout_seconds * 1000),
            ),
        )

        raw_text = response.text
        if not raw_text:
            raise JSONExtractionError("Gemini response contained no text content.")

        parsed = extract_json(raw_text)

        if "drawing_metadata" not in parsed or "mto_items" not in parsed:
            raise JSONExtractionError(
                "Gemini response JSON is missing required top-level keys "
                "('drawing_metadata', 'mto_items')."
            )

        logger.info("Gemini extraction succeeded for file_id=%s", file_id)
        return ExtractionResult(raw_data=parsed, mode="gemini", warnings=[])

    except Exception as exc:  # noqa: BLE001 - intentionally broad: any failure must degrade to mock mode
        logger.warning("Gemini extraction failed for file_id=%s: %s", file_id, exc)
        return ExtractionResult(
            raw_data=generate_mock_extraction(file_id),
            mode="mock",
            warnings=[
                f"Gemini extraction failed ({exc.__class__.__name__}); "
                "returning a mock MTO so the pipeline could complete."
            ],
        )
