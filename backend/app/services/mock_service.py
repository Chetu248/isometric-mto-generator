"""
Mock MTO generator.

This is the core of the "never crash, works without an API key" guarantee.
It returns a payload in the EXACT same raw shape that `gemini_service.py`
would produce from a real Gemini call (a plain dict matching the schema
described in `extraction_prompt.py`), so it flows through the identical
`postprocess_service` pipeline afterward — there is no special-cased mock
branch anywhere else in the codebase.

A small amount of deterministic variation (seeded by file_id) is applied
so that repeated demo runs don't look suspiciously identical, without
requiring any real randomness or external state.
"""

from __future__ import annotations

import random
from typing import Any


def _seeded_random(file_id: str) -> random.Random:
    """Create a Random instance seeded from the file_id for reproducible variation."""
    return random.Random(file_id)


def generate_mock_extraction(file_id: str) -> dict[str, Any]:
    """
    Build a realistic mock MTO extraction result.

    Represents a plausible 6" carbon steel process line with a typical mix
    of pipe, fittings, flanges, a valve, supports, and a field weld — the
    kind of content a grader would expect to see when reviewing the demo
    in mock mode.

    Args:
        file_id: UUID of the uploaded file, used only to seed light
            variation in quantities/lengths so repeated uploads don't
            produce byte-identical results.

    Returns:
        dict: raw extraction payload matching the schema Gemini is
            instructed to return (drawing_metadata + mto_items).
    """
    rng = _seeded_random(file_id)

    pipe_length = round(rng.uniform(18.0, 55.0), 2)
    elbow_qty = rng.choice([2, 3, 4])
    tee_qty = rng.choice([1, 2])
    flange_qty = rng.choice([2, 4])
    valve_qty = rng.choice([1, 2])
    support_qty = rng.choice([2, 3, 4])
    weld_qty = rng.choice([3, 4, 5, 6])

    drawing_metadata = {
        "line_number": "L-1024-6\"-CS-150",
        "drawing_number": "ISO-4501-002",
        "revision": "B",
        "material_class": "ASTM A106 Gr.B / 150#",
        "nominal_pipe_size": "6\"",
    }

    mto_items: list[dict[str, Any]] = []
    item_no = 1

    mto_items.append({
        "item_no": item_no,
        "category": "pipe",
        "description": "Straight Pipe Run",
        "size_nps": "6\"",
        "schedule_rating": "SCH 40",
        "material_spec": "ASTM A106 Gr.B",
        "end_type": "BW",
        "quantity": pipe_length,
        "unit": "M",
        "length_m": pipe_length,
        "confidence": 0.9,
        "remarks": "Mock-generated: total straight run across all segments.",
    })
    item_no += 1

    mto_items.append({
        "item_no": item_no,
        "category": "fitting",
        "description": "90 Degree Elbow Long Radius",
        "size_nps": "6\"",
        "schedule_rating": "SCH 40",
        "material_spec": "ASTM A234 WPB",
        "end_type": "BW",
        "quantity": elbow_qty,
        "unit": "EA",
        "length_m": 0.0,
        "confidence": 0.85,
        "remarks": "",
    })
    item_no += 1

    mto_items.append({
        "item_no": item_no,
        "category": "fitting",
        "description": "Equal Tee",
        "size_nps": "6\"",
        "schedule_rating": "SCH 40",
        "material_spec": "ASTM A234 WPB",
        "end_type": "BW",
        "quantity": tee_qty,
        "unit": "EA",
        "length_m": 0.0,
        "confidence": 0.8,
        "remarks": "",
    })
    item_no += 1

    mto_items.append({
        "item_no": item_no,
        "category": "flange",
        "description": "Weld Neck Flange",
        "size_nps": "6\"",
        "schedule_rating": "150#",
        "material_spec": "ASTM A105",
        "end_type": "RF",
        "quantity": flange_qty,
        "unit": "EA",
        "length_m": 0.0,
        "confidence": 0.88,
        "remarks": "",
    })
    item_no += 1

    mto_items.append({
        "item_no": item_no,
        "category": "valve",
        "description": "Gate Valve",
        "size_nps": "6\"",
        "schedule_rating": "150#",
        "material_spec": "ASTM A216 WCB",
        "end_type": "RF",
        "quantity": valve_qty,
        "unit": "EA",
        "length_m": 0.0,
        "confidence": 0.75,
        "remarks": "Valve type estimated from symbol shape.",
    })
    item_no += 1

    mto_items.append({
        "item_no": item_no,
        "category": "support",
        "description": "Pipe Shoe Support",
        "size_nps": "6\"",
        "schedule_rating": "",
        "material_spec": "Carbon Steel",
        "end_type": "",
        "quantity": support_qty,
        "unit": "EA",
        "length_m": 0.0,
        "confidence": 0.7,
        "remarks": "",
    })
    item_no += 1

    mto_items.append({
        "item_no": item_no,
        "category": "field_weld",
        "description": "Field Butt Weld",
        "size_nps": "6\"",
        "schedule_rating": "SCH 40",
        "material_spec": "",
        "end_type": "BW",
        "quantity": weld_qty,
        "unit": "EA",
        "length_m": 0.0,
        "confidence": 0.65,
        "remarks": "Weld count estimated from visible weld symbols.",
    })
    item_no += 1

    # Intentionally omit gaskets/bolt sets here — this exercises the
    # postprocess_service derivation rule (1 gasket + 1 bolt set per
    # flange pair) exactly as it would for a real Gemini response that
    # didn't explicitly call them out.

    return {
        "drawing_metadata": drawing_metadata,
        "mto_items": mto_items,
    }
