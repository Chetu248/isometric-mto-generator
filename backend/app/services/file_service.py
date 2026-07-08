"""
File service: validates incoming uploads and persists them to local storage.

This is the first stop in the extraction pipeline (see architecture
diagram). It never touches Gemini or PDF conversion — its only job is to
answer "is this a safe, well-formed upload?" and, if so, write it to disk
under a UUID-based filename for later stages to use.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile

from app.config import UPLOADS_DIR, get_settings
from app.utils.file_utils import (
    generate_stored_filename,
    get_extension,
    is_allowed_extension,
    is_allowed_mime_type,
    is_pdf,
)


class FileValidationError(Exception):
    """
    Raised when an uploaded file fails validation.

    Carries an `error_code` matching the `ErrorResponse.error_code` values
    documented in the API contract, so the router layer can translate this
    directly into a structured error response without inspecting message text.
    """

    def __init__(self, error_code: str, message: str) -> None:
        self.error_code = error_code
        self.message = message
        super().__init__(message)


@dataclass(frozen=True)
class StoredUpload:
    """Result of successfully saving an upload to local storage."""

    file_id: str
    original_filename: str
    stored_path: Path
    is_pdf: bool
    size_bytes: int
    warnings: list[str]


async def validate_and_store_upload(upload: UploadFile) -> StoredUpload:
    """
    Validate an uploaded file and persist it to local storage.

    Validation steps:
      1. Filename must be present.
      2. Extension must be in the allowed set (.png, .jpg, .jpeg, .pdf).
      3. Declared content-type, if present, should be consistent with the
         extension (soft check — mismatch is recorded as a warning, not a
         hard failure, since browsers are inconsistent about this header).
      4. File size must not exceed the configured maximum.

    Raises:
        FileValidationError: if the file is missing, has a disallowed
            extension, or exceeds the maximum allowed size.

    Returns:
        StoredUpload: metadata about the now-persisted file, including any
            non-fatal warnings collected along the way.
    """
    settings = get_settings()
    warnings: list[str] = []

    if not upload.filename:
        raise FileValidationError(
            error_code="INVALID_FILE_TYPE",
            message="No filename was provided with the upload.",
        )

    extension = get_extension(upload.filename)

    if not is_allowed_extension(upload.filename, settings.allowed_extensions):
        allowed = ", ".join(settings.allowed_extensions)
        raise FileValidationError(
            error_code="INVALID_FILE_TYPE",
            message=f"Unsupported file type '{extension or 'unknown'}'. Allowed types: {allowed}.",
        )

    if not is_allowed_mime_type(extension, upload.content_type):
        warnings.append(
            f"Declared content-type '{upload.content_type}' did not match the expected "
            f"type for '{extension}'; proceeding based on file extension."
        )

    # Read the full file into memory to check size and write to disk.
    # Uploads are capped at max_upload_size_mb (default 20MB), so this is
    # safe to hold in memory for a same-day assignment build.
    contents = await upload.read()
    size_bytes = len(contents)

    if size_bytes == 0:
        raise FileValidationError(
            error_code="INVALID_FILE_TYPE",
            message="The uploaded file is empty.",
        )

    if size_bytes > settings.max_upload_size_bytes:
        raise FileValidationError(
            error_code="FILE_TOO_LARGE",
            message=(
                f"File size ({size_bytes / (1024 * 1024):.1f} MB) exceeds the "
                f"maximum allowed size of {settings.max_upload_size_mb} MB."
            ),
        )

    file_id, stored_filename = generate_stored_filename(upload.filename)
    stored_path = UPLOADS_DIR / stored_filename
    stored_path.write_bytes(contents)

    return StoredUpload(
        file_id=file_id,
        original_filename=upload.filename,
        stored_path=stored_path,
        is_pdf=is_pdf(upload.filename),
        size_bytes=size_bytes,
        warnings=warnings,
    )
