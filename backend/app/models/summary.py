"""
Schema for the aggregated summary totals shown in the frontend's
"Summary Cards" panel.

This object is always computed by `postprocess_service` from the final
list of `MTOItem` rows — it is never trusted directly from raw Gemini
output — so the numbers shown to the user are guaranteed to be internally
consistent with the MTO table.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class MTOSummary(BaseModel):
    """
    Aggregate totals across all MTO items for a single drawing.

    Field names map directly to the six required summary cards:
    Pipe Length, Fittings, Flanges, Valves, Bolt Sets, Gaskets.
    """

    pipe_length_m: float = Field(
        default=0.0,
        ge=0.0,
        description="Total pipe run length in metres, summed across all 'pipe' category items.",
    )
    fittings_count: int = Field(
        default=0,
        ge=0,
        description="Total quantity of all 'fitting' category items (elbows, tees, reducers, caps, etc.).",
    )
    flanges_count: int = Field(
        default=0,
        ge=0,
        description="Total quantity of all 'flange' category items.",
    )
    valves_count: int = Field(
        default=0,
        ge=0,
        description="Total quantity of all 'valve' category items.",
    )
    bolt_sets_count: int = Field(
        default=0,
        ge=0,
        description="Total quantity of bolt sets, including any derived from flange pairs.",
    )
    gaskets_count: int = Field(
        default=0,
        ge=0,
        description="Total quantity of gaskets, including any derived from flange pairs.",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "pipe_length_m": 42.5,
                "fittings_count": 8,
                "flanges_count": 4,
                "valves_count": 2,
                "bolt_sets_count": 2,
                "gaskets_count": 2,
            }
        }
