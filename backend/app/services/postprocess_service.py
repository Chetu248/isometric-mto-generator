"""
Post-processing service.

Takes the raw extraction dict (from either `gemini_service` or
`mock_service` — both produce the identical shape) and turns it into
validated, normalized domain objects:

  1. Normalize units, categories, and NPS strings on every raw item.
  2. Validate everything through Pydantic (`DrawingMetadata`, `MTOItem`).
  3. Derive gaskets and bolt sets from flange pairs if they were not
     explicitly extracted.
  4. Compute the `MTOSummary` totals used by the frontend's summary cards.

This is the single place where "business rules" about piping MTOs live,
kept separate from both the AI-calling code and the validation schemas.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from app.models.drawing_metadata import DrawingMetadata
from app.models.mto_item import CategoryEnum, MTOItem, UnitEnum
from app.models.summary import MTOSummary
from app.utils.unit_utils import normalize_category, normalize_length_to_metres, normalize_nps


@dataclass(frozen=True)
class PostprocessResult:
    """Fully validated, normalized output ready to be returned to the frontend."""

    drawing_metadata: DrawingMetadata
    mto_items: list[MTOItem]
    summary: MTOSummary
    warnings: list[str] = field(default_factory=list)


def _build_drawing_metadata(raw: dict[str, Any]) -> DrawingMetadata:
    """Validate the drawing_metadata block, tolerating missing keys via model defaults."""
    return DrawingMetadata(
        line_number=str(raw.get("line_number") or "UNKNOWN"),
        drawing_number=str(raw.get("drawing_number") or "UNKNOWN"),
        revision=str(raw.get("revision") or "0"),
        material_class=str(raw.get("material_class") or "UNKNOWN"),
        nominal_pipe_size=normalize_nps(raw.get("nominal_pipe_size")),
    )


def _coerce_float(value: Any, default: float = 0.0) -> float:
    """Best-effort conversion of a raw value to float, never raising."""
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _build_mto_item(raw: dict[str, Any], item_no: int, warnings: list[str]) -> MTOItem:
    """
    Normalize a single raw MTO item dict and validate it into an `MTOItem`.

    Any per-field problem (bad category, unparseable quantity, etc.) is
    repaired with a safe default and recorded as a warning rather than
    raising, so one malformed row never fails the entire extraction.
    """
    category_raw = raw.get("category", "")
    category = normalize_category(category_raw)
    if category == "other" and category_raw and str(category_raw).lower() != "other":
        warnings.append(f"Item {item_no}: unrecognized category '{category_raw}' mapped to 'other'.")

    unit_raw = str(raw.get("unit", "EA")).strip().upper()
    unit = unit_raw if unit_raw in ("EA", "M") else "EA"
    if unit_raw not in ("EA", "M"):
        warnings.append(f"Item {item_no}: unrecognized unit '{unit_raw}' defaulted to 'EA'.")

    quantity = _coerce_float(raw.get("quantity"), default=0.0)

    # length_m may arrive as a plain number or a unit-suffixed string
    # (e.g. "1200mm") depending on how the model formatted its output.
    length_m = normalize_length_to_metres(raw.get("length_m"))

    confidence = _coerce_float(raw.get("confidence"), default=0.5)
    confidence = min(max(confidence, 0.0), 1.0)

    return MTOItem(
        item_no=item_no,
        category=CategoryEnum(category),
        description=str(raw.get("description") or "Unspecified item"),
        size_nps=normalize_nps(raw.get("size_nps")) if raw.get("size_nps") else "",
        schedule_rating=str(raw.get("schedule_rating") or ""),
        material_spec=str(raw.get("material_spec") or ""),
        end_type=str(raw.get("end_type") or ""),
        quantity=quantity,
        unit=UnitEnum(unit),
        length_m=length_m,
        confidence=confidence,
        remarks=str(raw.get("remarks") or ""),
    )


def _derive_gaskets_and_bolt_sets(items: list[MTOItem], warnings: list[str]) -> list[MTOItem]:
    """
    Apply the derivation rule: if flanges exist but gaskets/bolt sets were
    not explicitly extracted, derive 1 gasket + 1 bolt set per flange pair.

    A "flange pair" is approximated as two flanges forming one bolted
    joint, so derived quantity = floor(flange_count / 2). This is a
    documented engineering approximation (see README limitations) rather
    than an exact joint-by-joint read of the drawing.
    """
    flange_count = sum(item.quantity for item in items if item.category == CategoryEnum.FLANGE)
    has_gaskets = any(item.category == CategoryEnum.GASKET for item in items)
    has_bolt_sets = any(item.category == CategoryEnum.BOLT_SET for item in items)

    if flange_count <= 0 or (has_gaskets and has_bolt_sets):
        return items

    flange_pairs = math.floor(flange_count / 2)
    if flange_pairs <= 0:
        return items

    next_item_no = max((item.item_no for item in items), default=0) + 1
    derived_items = list(items)

    if not has_gaskets:
        derived_items.append(
            MTOItem(
                item_no=next_item_no,
                category=CategoryEnum.GASKET,
                description="Spiral Wound Gasket",
                size_nps="",
                schedule_rating="",
                material_spec="",
                end_type="",
                quantity=flange_pairs,
                unit=UnitEnum.EA,
                length_m=0.0,
                confidence=0.5,
                remarks=f"Derived: 1 gasket per flange pair ({flange_pairs} pairs from {int(flange_count)} flanges).",
            )
        )
        warnings.append(
            f"No gaskets were explicitly extracted; derived {flange_pairs} gasket(s) "
            f"from {int(flange_count)} flange(s)."
        )
        next_item_no += 1

    if not has_bolt_sets:
        derived_items.append(
            MTOItem(
                item_no=next_item_no,
                category=CategoryEnum.BOLT_SET,
                description="Stud Bolt Set with Nuts",
                size_nps="",
                schedule_rating="",
                material_spec="",
                end_type="",
                quantity=flange_pairs,
                unit=UnitEnum.EA,
                length_m=0.0,
                confidence=0.5,
                remarks=f"Derived: 1 bolt set per flange pair ({flange_pairs} pairs from {int(flange_count)} flanges).",
            )
        )
        warnings.append(
            f"No bolt sets were explicitly extracted; derived {flange_pairs} bolt set(s) "
            f"from {int(flange_count)} flange(s)."
        )

    return derived_items


def _compute_summary(items: list[MTOItem]) -> MTOSummary:
    """Aggregate MTO items into the six summary card totals."""
    return MTOSummary(
        pipe_length_m=round(sum(item.length_m for item in items if item.category == CategoryEnum.PIPE), 3),
        fittings_count=int(sum(item.quantity for item in items if item.category == CategoryEnum.FITTING)),
        flanges_count=int(sum(item.quantity for item in items if item.category == CategoryEnum.FLANGE)),
        valves_count=int(sum(item.quantity for item in items if item.category == CategoryEnum.VALVE)),
        bolt_sets_count=int(sum(item.quantity for item in items if item.category == CategoryEnum.BOLT_SET)),
        gaskets_count=int(sum(item.quantity for item in items if item.category == CategoryEnum.GASKET)),
    )


def run_postprocessing(raw_data: dict[str, Any]) -> PostprocessResult:
    """
    Run the full post-processing pipeline on a raw extraction dict.

    Args:
        raw_data: dict with "drawing_metadata" and "mto_items" keys, as
            produced by either `gemini_service` or `mock_service`.

    Returns:
        PostprocessResult: validated metadata, normalized items (including
            any derived gaskets/bolt sets), computed summary, and a list
            of human-readable warnings describing any repairs made.
    """
    warnings: list[str] = []

    drawing_metadata = _build_drawing_metadata(raw_data.get("drawing_metadata", {}) or {})

    raw_items = raw_data.get("mto_items", []) or []
    items: list[MTOItem] = []

    for index, raw_item in enumerate(raw_items, start=1):
        if not isinstance(raw_item, dict):
            warnings.append(f"Skipped malformed MTO item at position {index} (not a JSON object).")
            continue
        try:
            item = _build_mto_item(raw_item, item_no=len(items) + 1, warnings=warnings)
            items.append(item)
        except Exception as exc:  # noqa: BLE001 - one bad row must not fail the whole extraction
            warnings.append(f"Skipped unparseable MTO item at position {index}: {exc}")

    items = _derive_gaskets_and_bolt_sets(items, warnings)
    summary = _compute_summary(items)

    return PostprocessResult(
        drawing_metadata=drawing_metadata,
        mto_items=items,
        summary=summary,
        warnings=warnings,
    )
