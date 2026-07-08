"""
PDF -> image conversion service.

Gemini Vision accepts image input, not PDF documents directly, so any PDF
upload must be rasterized to an image before it can be sent for extraction.
This uses PyMuPDF (`fitz`) rather than `pdf2image` because it has no
external system dependency (no poppler binary required), which matters for
a same-day build where environment setup time is precious.
"""

from __future__ import annotations

from pathlib import Path

import fitz  # PyMuPDF

# Render at a higher DPI than the PDF default (72) so text and symbols on
# technical drawings remain legible to Gemini Vision after rasterization.
_RENDER_DPI = 200


class PDFConversionError(Exception):
    """Raised when a PDF cannot be opened or rendered to an image."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def convert_first_page_to_png(pdf_path: Path) -> bytes:
    """
    Render the first page of a PDF to PNG image bytes.

    Only the first page is converted because isometric drawing submissions
    for this assignment are expected to be single-drawing documents; this
    keeps the pipeline simple and fast for a same-day build.

    Raises:
        PDFConversionError: if the file cannot be opened, contains no
            pages, or rendering fails for any reason.

    Returns:
        bytes: PNG-encoded image data of the first page.
    """
    try:
        document = fitz.open(pdf_path)
    except Exception as exc:  # noqa: BLE001 - any fitz failure should degrade gracefully
        raise PDFConversionError(f"Could not open PDF file: {exc}") from exc

    try:
        if document.page_count == 0:
            raise PDFConversionError("The PDF file contains no pages.")

        first_page = document.load_page(0)
        zoom = _RENDER_DPI / 72
        matrix = fitz.Matrix(zoom, zoom)
        pixmap = first_page.get_pixmap(matrix=matrix)

        return pixmap.tobytes("png")
    except PDFConversionError:
        raise
    except Exception as exc:  # noqa: BLE001 - rendering failures also degrade gracefully
        raise PDFConversionError(f"Failed to render PDF page to image: {exc}") from exc
    finally:
        document.close()
