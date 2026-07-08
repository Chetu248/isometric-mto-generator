"""
Defensive JSON parsing utilities.

Even with explicit instructions to "return ONLY JSON", LLMs occasionally:
  - wrap output in ```json ... ``` markdown fences
  - prepend a sentence like "Here is the extracted data:"
  - include trailing commentary after the JSON object
  - use smart quotes or trailing commas

This module exists to absorb all of that noise so that `gemini_service.py`
can call `extract_json(raw_text)` and get either a clean dict or a raised
`JSONExtractionError`, which the caller then turns into a mock-mode
fallback rather than a crash.
"""

from __future__ import annotations

import json
import re
from typing import Any


class JSONExtractionError(Exception):
    """Raised when no valid JSON object could be extracted from model output."""


_CODE_FENCE_PATTERN = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)


def _strip_code_fences(text: str) -> str:
    """Remove ```json ... ``` or ``` ... ``` fences, keeping only their contents."""
    match = _CODE_FENCE_PATTERN.search(text)
    if match:
        return match.group(1).strip()
    return text.strip()


def _extract_outermost_braces(text: str) -> str:
    """
    Extract the substring spanning the first '{' to the last matching '}'.

    This guards against leading/trailing prose that isn't wrapped in code
    fences, e.g. "Here is the JSON: {...} Let me know if you need changes."
    """
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise JSONExtractionError("No JSON object braces found in model output.")

    return text[start : end + 1]


def _fix_common_json_issues(text: str) -> str:
    """Repair frequent LLM JSON mistakes: trailing commas and smart quotes."""
    # Replace smart/curly quotes with straight quotes.
    text = (
        text.replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2018", "'")
        .replace("\u2019", "'")
    )

    # Remove trailing commas before a closing brace or bracket, e.g. `"a": 1,}`.
    text = re.sub(r",\s*([\]}])", r"\1", text)

    return text


def extract_json(raw_text: str) -> dict[str, Any]:
    """
    Parse a dict out of raw LLM text output, tolerating common formatting noise.

    Order of operations:
      1. Strip markdown code fences if present.
      2. Isolate the outermost {...} span to drop stray prose.
      3. Repair common JSON syntax issues (trailing commas, smart quotes).
      4. Parse with `json.loads`.

    Raises:
        JSONExtractionError: if no valid JSON object can be recovered at all.
    """
    if not raw_text or not raw_text.strip():
        raise JSONExtractionError("Model output was empty.")

    candidate = _strip_code_fences(raw_text)
    candidate = _extract_outermost_braces(candidate)
    candidate = _fix_common_json_issues(candidate)

    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise JSONExtractionError(f"Failed to parse JSON after cleanup: {exc}") from exc

    if not isinstance(parsed, dict):
        raise JSONExtractionError("Parsed JSON is not an object at the top level.")

    return parsed
