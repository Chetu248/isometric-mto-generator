"""
Gemini Vision extraction prompt.

Kept isolated from `gemini_service.py` so the prompt can be iterated on,
versioned, or A/B tested independently of the API-calling logic. This is
the ONLY place in the codebase that defines what we ask Gemini to do.
"""

from __future__ import annotations

# The exact JSON shape Gemini must return. Kept as a raw string (rather than
# generated from the Pydantic models) so the prompt is self-contained and
# human-readable/editable without touching model code — Pydantic validation
# in `gemini_service.py` is still the authoritative enforcement layer.
_JSON_SCHEMA_DESCRIPTION = """
{
  "drawing_metadata": {
    "line_number": "string",
    "drawing_number": "string",
    "revision": "string",
    "material_class": "string",
    "nominal_pipe_size": "string"
  },
  "mto_items": [
    {
      "item_no": integer starting at 1,
      "category": one of "pipe" | "fitting" | "flange" | "valve" | "support" | "gasket" | "bolt_set" | "field_weld" | "other",
      "description": "string, e.g. '90 Degree Elbow Long Radius'",
      "size_nps": "string, e.g. '6\\"' or 'DN150'",
      "schedule_rating": "string, e.g. 'SCH 40' or '150#'",
      "material_spec": "string, e.g. 'ASTM A106 Gr.B'",
      "end_type": "string, e.g. 'BW', 'RF', 'THD', 'SW'",
      "quantity": number,
      "unit": "EA" or "M",
      "length_m": number (only nonzero for pipe segments, in metres),
      "confidence": number between 0.0 and 1.0,
      "remarks": "string, optional notes"
    }
  ]
}
""".strip()


SYSTEM_INSTRUCTION = """
You are a senior piping engineering expert with 20+ years of experience
reading isometric piping drawings (ISOs) and producing Material Take Off
(MTO) reports for industrial EPC projects.

You will be shown an image of a single isometric piping drawing. Your job
is to carefully read it and extract a complete, structured Material Take
Off, exactly as an experienced piping quantity surveyor would.
""".strip()


def build_extraction_prompt() -> str:
    """
    Build the full user-turn prompt sent alongside the drawing image.

    Returns a single string combining task instructions, the extraction
    checklist, output-format rules, and the exact JSON schema Gemini must
    conform to.
    """
    return f"""
{SYSTEM_INSTRUCTION}

TASK:
Read the attached isometric piping drawing image and extract the following
information:

1. Drawing metadata (from the title block):
   - Line Number
   - Drawing Number
   - Revision
   - Material Class
   - Nominal Pipe Size

2. Every physical component shown on the drawing, itemized as individual
   Material Take Off entries, including:
   - Pipe Segments (report total straight pipe run length in metres)
   - Fittings (elbows, tees, reducers, caps, couplings, etc.)
   - Flanges (weld neck, slip-on, blind, etc.)
   - Valves (gate, globe, ball, check, control, etc.)
   - Supports (pipe shoes, hangers, guides, anchors)
   - Gaskets
   - Bolt Sets
   - Field Welds

RULES FOR YOUR RESPONSE:
- Return ONLY valid JSON. Never wrap it in markdown code fences.
- Never include any explanation, preamble, commentary, or prose of any
  kind before or after the JSON.
- The JSON must exactly match this schema (types and field names must be
  followed precisely):

{_JSON_SCHEMA_DESCRIPTION}

HANDLING UNCERTAINTY:
- If the drawing is unclear, low-resolution, partially cropped, or a value
  cannot be read with certainty, DO NOT skip the item. Instead, provide your
  best engineering estimate and set "confidence" to a lower value
  (e.g. 0.3-0.6) to reflect that uncertainty.
- If a title block field is genuinely not visible anywhere on the drawing,
  use the string "UNKNOWN" for that field rather than omitting it.
- If flanges are visible but gaskets or bolt sets are not explicitly
  labeled, you do not need to guess them — downstream processing will
  derive standard gasket/bolt set quantities from flange pairs
  automatically.
- Every item in "mto_items" must have a unique, sequential "item_no"
  starting at 1.

Begin extraction now. Respond with the JSON object only.
""".strip()
