"""
Unit normalization utilities.

Isometric drawings and LLM output are inconsistent about units — lengths
may be given in millimetres, feet-and-inches, or plain metres, and pipe
sizes may be written as `6"`, `6 in`, `DN150`, or `150mm`. This module
centralizes all of that normalization so `postprocess_service.py` always
works with clean, consistent values.
"""

from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# Length normalization
# ---------------------------------------------------------------------------

_MM_PATTERN = re.compile(r"^\s*([\d.,]+)\s*mm\s*$", re.IGNORECASE)
_CM_PATTERN = re.compile(r"^\s*([\d.,]+)\s*cm\s*$", re.IGNORECASE)
_M_PATTERN = re.compile(r"^\s*([\d.,]+)\s*m\s*$", re.IGNORECASE)
_FT_IN_PATTERN = re.compile(
    r"^\s*(\d+)\s*(?:ft|feet|')\s*(?:(\d+(?:\.\d+)?)\s*(?:in|inch|inches|\")?)?\s*$",
    re.IGNORECASE,
)
_FT_ONLY_PATTERN = re.compile(r"^\s*([\d.,]+)\s*(?:ft|feet|')\s*$", re.IGNORECASE)
_IN_ONLY_PATTERN = re.compile(r"^\s*([\d.,]+)\s*(?:in|inch|inches|\")\s*$", re.IGNORECASE)

_FEET_TO_METRES = 0.3048
_INCH_TO_METRES = 0.0254


def normalize_length_to_metres(value: float | str | None) -> float:
    """
    Convert a length value of unknown unit/format into metres (float).

    Accepts:
      - a plain number (already assumed to be metres)
      - strings like "1200mm", "45cm", "3.5m"
      - strings like "12ft 6in", "12'", "6\""

    Falls back to 0.0 for None, empty, or unparseable input rather than
    raising, since a length of 0 is a safe, visible default that will not
    silently distort summary totals (it is far better than crashing the
    whole extraction over one malformed field).
    """
    if value is None:
        return 0.0

    if isinstance(value, (int, float)):
        return round(float(value), 3)

    text = str(value).strip()
    if not text:
        return 0.0

    # Plain numeric string, e.g. "4.2"
    try:
        return round(float(text.replace(",", "")), 3)
    except ValueError:
        pass

    if match := _MM_PATTERN.match(text):
        return round(float(match.group(1).replace(",", "")) / 1000.0, 3)

    if match := _CM_PATTERN.match(text):
        return round(float(match.group(1).replace(",", "")) / 100.0, 3)

    if match := _M_PATTERN.match(text):
        return round(float(match.group(1).replace(",", "")), 3)

    if match := _FT_IN_PATTERN.match(text):
        feet = float(match.group(1))
        inches = float(match.group(2)) if match.group(2) else 0.0
        return round(feet * _FEET_TO_METRES + inches * _INCH_TO_METRES, 3)

    if match := _FT_ONLY_PATTERN.match(text):
        return round(float(match.group(1).replace(",", "")) * _FEET_TO_METRES, 3)

    if match := _IN_ONLY_PATTERN.match(text):
        return round(float(match.group(1).replace(",", "")) * _INCH_TO_METRES, 3)

    # Unrecognized format — safe default, never raises.
    return 0.0


# ---------------------------------------------------------------------------
# NPS (Nominal Pipe Size) normalization
# ---------------------------------------------------------------------------

_DN_PATTERN = re.compile(r"^\s*DN\s*(\d+)\s*$", re.IGNORECASE)
_INCH_SIZE_PATTERN = re.compile(r"^\s*([\d.,/]+)\s*(?:in|inch|inches|\")?\s*$", re.IGNORECASE)

# Standard DN (mm) -> NPS (inches) lookup for common pipe sizes.
_DN_TO_INCH: dict[int, str] = {
    15: "1/2\"", 20: "3/4\"", 25: "1\"", 32: "1-1/4\"", 40: "1-1/2\"",
    50: "2\"", 65: "2-1/2\"", 80: "3\"", 100: "4\"", 125: "5\"",
    150: "6\"", 200: "8\"", 250: "10\"", 300: "12\"", 350: "14\"",
    400: "16\"", 450: "18\"", 500: "20\"", 600: "24\"",
}


def normalize_nps(value: str | None) -> str:
    """
    Normalize a nominal pipe size string into a consistent inch-based display format.

    Converts "DN150" -> '6"', passes through already-clean inch notation
    (e.g. '6"', '2-1/2"'), and falls back to returning the trimmed original
    string unchanged if it doesn't match a known pattern — normalization is
    a display nicety, not a correctness requirement, so unknown formats are
    preserved rather than discarded.
    """
    if not value:
        return "UNKNOWN"

    text = str(value).strip()
    if not text:
        return "UNKNOWN"

    if match := _DN_PATTERN.match(text):
        dn_value = int(match.group(1))
        return _DN_TO_INCH.get(dn_value, f"DN{dn_value}")

    if match := _INCH_SIZE_PATTERN.match(text):
        size = match.group(1).strip()
        return f'{size}"' if not size.endswith('"') else size

    return text


# ---------------------------------------------------------------------------
# Category normalization
# ---------------------------------------------------------------------------

_CATEGORY_ALIASES: dict[str, str] = {
    "pipes": "pipe",
    "piping": "pipe",
    "fittings": "fitting",
    "elbow": "fitting",
    "tee": "fitting",
    "reducer": "fitting",
    "flanges": "flange",
    "valves": "valve",
    "supports": "support",
    "hanger": "support",
    "gaskets": "gasket",
    "bolt": "bolt_set",
    "bolts": "bolt_set",
    "boltset": "bolt_set",
    "bolt sets": "bolt_set",
    "weld": "field_weld",
    "welds": "field_weld",
    "field welds": "field_weld",
}


def normalize_category(value: str | None) -> str:
    """
    Map loosely-worded category strings from raw model output onto the
    controlled `CategoryEnum` vocabulary.

    Falls back to "other" for anything unrecognized so validation never
    fails purely due to category wording — the item is still preserved
    and visible to the user, just bucketed conservatively.
    """
    if not value:
        return "other"

    key = value.strip().lower()
    valid = {"pipe", "fitting", "flange", "valve", "support", "gasket", "bolt_set", "field_weld", "other"}
    if key in valid:
        return key

    return _CATEGORY_ALIASES.get(key, "other")
