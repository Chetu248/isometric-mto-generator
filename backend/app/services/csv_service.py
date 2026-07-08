"""
CSV generation service.

Builds the downloadable Material Take Off CSV from validated `MTOItem`
objects, and caches it to local storage (`EXPORTS_DIR`) keyed by
`file_id` so `GET /api/export/csv` can serve it without recomputing
anything or requiring a database.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path

from app.config import EXPORTS_DIR
from app.models.drawing_metadata import DrawingMetadata
from app.models.mto_item import MTOItem
from app.models.summary import MTOSummary

# Column order matches the required MTO table columns exactly, so the CSV
# and the frontend table are always in sync.
_MTO_COLUMNS: list[str] = [
    "item_no",
    "category",
    "description",
    "size_nps",
    "schedule_rating",
    "material_spec",
    "end_type",
    "quantity",
    "unit",
    "length_m",
    "confidence",
    "remarks",
]


def _metadata_header_lines(drawing_metadata: DrawingMetadata, summary: MTOSummary) -> list[str]:
    """
    Build commented (#-prefixed) header lines with drawing metadata and
    summary totals, placed above the CSV table for human context when the
    file is opened directly. Most spreadsheet tools and `csv.reader`
    ignore or skip these gracefully since they don't match the column count.
    """
    return [
        f"# Line Number: {drawing_metadata.line_number}",
        f"# Drawing Number: {drawing_metadata.drawing_number}",
        f"# Revision: {drawing_metadata.revision}",
        f"# Material Class: {drawing_metadata.material_class}",
        f"# Nominal Pipe Size: {drawing_metadata.nominal_pipe_size}",
        "#",
        f"# Summary -- Pipe Length (m): {summary.pipe_length_m}",
        f"# Summary -- Fittings: {summary.fittings_count}",
        f"# Summary -- Flanges: {summary.flanges_count}",
        f"# Summary -- Valves: {summary.valves_count}",
        f"# Summary -- Bolt Sets: {summary.bolt_sets_count}",
        f"# Summary -- Gaskets: {summary.gaskets_count}",
        "#",
    ]


def generate_csv_text(
    drawing_metadata: DrawingMetadata,
    mto_items: list[MTOItem],
    summary: MTOSummary,
) -> str:
    """
    Generate the full CSV file content as a string.

    Includes a commented metadata/summary header block followed by the
    MTO table with the exact required column order.
    """
    buffer = io.StringIO()

    for line in _metadata_header_lines(drawing_metadata, summary):
        buffer.write(line + "\n")

    writer = csv.DictWriter(buffer, fieldnames=_MTO_COLUMNS)
    writer.writeheader()

    for item in mto_items:
        writer.writerow(
            {
                "item_no": item.item_no,
                "category": item.category.value,
                "description": item.description,
                "size_nps": item.size_nps,
                "schedule_rating": item.schedule_rating,
                "material_spec": item.material_spec,
                "end_type": item.end_type,
                "quantity": item.quantity,
                "unit": item.unit.value,
                "length_m": item.length_m,
                "confidence": item.confidence,
                "remarks": item.remarks,
            }
        )

    return buffer.getvalue()


def _export_path(file_id: str) -> Path:
    """Return the local storage path for a given file_id's cached CSV export."""
    return EXPORTS_DIR / f"{file_id}.csv"


def save_csv_export(
    file_id: str,
    drawing_metadata: DrawingMetadata,
    mto_items: list[MTOItem],
    summary: MTOSummary,
) -> Path:
    """
    Generate and persist the CSV for a given file_id, so it can be served
    later by `GET /api/export/csv` without recomputing anything.

    Returns:
        Path: the local filesystem path the CSV was written to.
    """
    csv_text = generate_csv_text(drawing_metadata, mto_items, summary)
    path = _export_path(file_id)
    path.write_text(csv_text, encoding="utf-8")
    return path


def load_csv_export(file_id: str) -> str | None:
    """
    Load a previously-generated CSV for a given file_id.

    Returns:
        str | None: the CSV file content, or None if no export exists for
            this file_id (e.g. invalid/expired file_id from the client).
    """
    path = _export_path(file_id)
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")
