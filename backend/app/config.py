"""
Application configuration for the Isometric Drawing -> MTO Generator backend.

This module centralizes all environment-driven settings so that no other
module reads `os.environ` directly. It also determines whether the app is
running in "mock mode" (no Gemini API key configured or key is a placeholder),
which is the core mechanism that guarantees the app never crashes even when
the AI provider is unavailable.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Base paths
# ---------------------------------------------------------------------------

# backend/app/config.py -> backend/app -> backend
BASE_DIR: Path = Path(__file__).resolve().parent.parent
STORAGE_DIR: Path = BASE_DIR / "app" / "storage"
UPLOADS_DIR: Path = STORAGE_DIR / "uploads"
EXPORTS_DIR: Path = STORAGE_DIR / "exports"


def _ensure_storage_dirs() -> None:
    """Create local storage directories on startup if they do not exist."""
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Settings model
# ---------------------------------------------------------------------------

class Settings(BaseModel):
    """
    Strongly-typed application settings, sourced from environment variables.

    Any value that is missing or clearly a placeholder falls back to a safe
    default, and `gemini_configured` is computed so the rest of the app can
    make a single, reliable decision about whether to call the real Gemini
    API or fall back to the mock MTO generator.
    """

    app_name: str = "Isometric Drawing to MTO Generator"
    app_version: str = "1.0.0"

    # Gemini
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    gemini_timeout_seconds: int = 45

    # Uploads
    max_upload_size_mb: int = 20
    allowed_extensions: tuple[str, ...] = (".png", ".jpg", ".jpeg", ".pdf")

    # CORS
    allowed_origins: tuple[str, ...] = (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    )

    @property
    def gemini_configured(self) -> bool:
        """
        True only if a real-looking Gemini API key is present.

        Guards against common placeholder values (e.g. "your-api-key-here")
        so that a half-filled .env still safely triggers mock mode instead
        of sending a doomed request to Gemini.
        """
        if not self.gemini_api_key:
            return False

        placeholder_markers = ("your-api-key", "changeme", "placeholder", "xxxx")
        lowered = self.gemini_api_key.strip().lower()

        if not lowered:
            return False
        if any(marker in lowered for marker in placeholder_markers):
            return False

        return True

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


# ---------------------------------------------------------------------------
# Settings factory (cached singleton)
# ---------------------------------------------------------------------------

@lru_cache
def get_settings() -> Settings:
    """
    Build and cache the Settings singleton.

    Using lru_cache means environment variables are read once per process,
    which is fine for this app (no runtime env reloading is required) and
    keeps every import of `get_settings()` returning the same instance.
    """
    _ensure_storage_dirs()

    raw_max_size = os.getenv("MAX_UPLOAD_SIZE_MB")
    raw_timeout = os.getenv("GEMINI_TIMEOUT_SECONDS")

    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        gemini_timeout_seconds=int(raw_timeout) if raw_timeout else 45,
        max_upload_size_mb=int(raw_max_size) if raw_max_size else 20,
    )
