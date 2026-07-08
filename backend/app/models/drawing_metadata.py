"""
Schema for the metadata block extracted from the top of an isometric
piping drawing (title block / drawing header information).
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class DrawingMetadata(BaseModel):
    """
    Metadata read from the drawing's title block.

    All fields are strings because real-world drawings are inconsistent in
    formatting (e.g. revision may be "A", "0", "Rev.2"), and this data is
    descriptive, not computational — it is never used in arithmetic, so
    there is no benefit to stricter typing here.

    Defaults are provided so that a partially-uncertain Gemini response (or
    the mock generator) can still pass validation without every field being
    guaranteed present in the raw model output.
    """

    line_number: str = Field(
        default="UNKNOWN",
        description="Piping line number as shown on the isometric, e.g. 'L-1024-6\"-CS-150'.",
    )
    drawing_number: str = Field(
        default="UNKNOWN",
        description="Drawing/document number from the title block, e.g. 'ISO-4501-002'.",
    )
    revision: str = Field(
        default="0",
        description="Revision code/number shown on the drawing, e.g. 'A', '0', '2'.",
    )
    material_class: str = Field(
        default="UNKNOWN",
        description="Piping material class/spec, e.g. '150#', 'A106 Gr.B'.",
    )
    nominal_pipe_size: str = Field(
        default="UNKNOWN",
        description="Primary nominal pipe size (NPS) of the main run, e.g. '6\"', 'DN150'.",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "line_number": "L-1024-6\"-CS-150",
                "drawing_number": "ISO-4501-002",
                "revision": "B",
                "material_class": "ASTM A106 Gr.B / 150#",
                "nominal_pipe_size": "6\"",
            }
        }
