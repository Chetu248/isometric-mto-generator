"""
File validation and naming utilities.

Used by `file_service.py` to validate uploads before they are ever passed
to the PDF conversion or Gemini pipeline, and to generate collision-free
filenames for local storage.
"""

from __future__ import annotations

import uuid
from pathlib import Path

# MIME types accepted for upload, mapped by extension for reference/validation.
_ALLOWED_MIME_TYPES: dict[str, tuple[str, ...]] = {
    ".png": ("image/png",),
    ".jpg": ("image/jpeg",),
    ".jpeg": ("image/jpeg",),
    ".pdf": ("application/pdf",),
}


def get_extension(filename: str) -> str:
    """Return the lowercase extension of a filename, including the leading dot."""
    return Path(filename).suffix.lower()


def is_allowed_extension(filename: str, allowed_extensions: tuple[str, ...]) -> bool:
    """Check whether a filename's extension is in the allowed set."""
    return get_extension(filename) in allowed_extensions


def is_allowed_mime_type(extension: str, content_type: str | None) -> bool:
    """
    Check whether a declared MIME type is consistent with the file extension.

    Browsers/clients don't always set `content_type` reliably, so this is
    treated as a soft check in `file_service.py` (a mismatch generates a
    warning, not necessarily a hard rejection) rather than the sole gate.
    """
    if not content_type:
        return True  # No content-type provided; extension check already gates this.

    expected = _ALLOWED_MIME_TYPES.get(extension, ())
    return content_type.lower() in expected


def is_pdf(filename: str) -> bool:
    """Convenience check for whether a file is a PDF, used to trigger PDF->image conversion."""
    return get_extension(filename) == ".pdf"


def generate_stored_filename(original_filename: str) -> tuple[str, str]:
    """
    Generate a unique, collision-free filename for local storage.

    Returns a tuple of (file_id, stored_filename), where `file_id` is a bare
    UUID used as the lookup key for later CSV export, and `stored_filename`
    preserves the original extension (e.g. "b3f1a2e4....png").
    """
    file_id = str(uuid.uuid4())
    extension = get_extension(original_filename)
    stored_filename = f"{file_id}{extension}"
    return file_id, stored_filename


def human_readable_size(num_bytes: int) -> str:
    """Format a byte count as a human-readable string, e.g. '2.3 MB'."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"
