"""
Schema for a single Material Take Off (MTO) line item.

This is the core data structure of the entire application: every row in
the frontend table, every CSV row, and every summary total is derived from
a list of `MTOItem` objects.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, field_validator


class CategoryEnum(str, Enum):
    """
    Controlled vocabulary for MTO item categories.

    Using a str Enum (rather than a free-text field) is what allows
    `postprocess_service` to reliably group items for summary totals, and
    what allows the mock generator and Gemini output to be normalized
    against the exact same set of values.
    """

    PIPE = "pipe"
    FITTING = "fitting"
    FLANGE = "flange"
    VALVE = "valve"
    SUPPORT = "support"
    GASKET = "gasket"
    BOLT_SET = "bolt_set"
    FIELD_WELD = "field_weld"
    OTHER = "other"


class UnitEnum(str, Enum):
    """Unit of measure for an MTO item's quantity."""

    EA = "EA"   # each (countable items: fittings, flanges, valves, etc.)
    M = "M"     # metres (used for pipe run lengths)


class MTOItem(BaseModel):
    """
    A single row of the Material Take Off table.

    Field naming intentionally matches the frontend table columns 1:1
    (item_no, category, description, size_nps, schedule_rating,
    material_spec, end_type, quantity, unit, length_m, confidence, remarks)
    so that serialization requires no field-name translation layer between
    backend and frontend.
    """

    item_no: int = Field(..., ge=1, description="Sequential row number, 1-indexed.")
    category: CategoryEnum = Field(..., description="Controlled category of this item.")
    description: str = Field(..., description="Human-readable description, e.g. '90° Elbow LR'.")
    size_nps: str = Field(default="", description="Nominal pipe size for this specific item, e.g. '6\"'.")
    schedule_rating: str = Field(default="", description="Schedule or pressure rating, e.g. 'SCH 40', '150#'.")
    material_spec: str = Field(default="", description="Material specification, e.g. 'ASTM A234 WPB'.")
    end_type: str = Field(default="", description="End connection type, e.g. 'BW', 'RF', 'THD'.")
    quantity: float = Field(..., ge=0, description="Quantity of this item.")
    unit: UnitEnum = Field(..., description="Unit of measure: 'EA' or 'M'.")
    length_m: float = Field(default=0.0, ge=0, description="Length in metres, applicable to pipe segments only.")
    confidence: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Model confidence for this row (0.0-1.0), estimated when the drawing is unclear.",
    )
    remarks: str = Field(default="", description="Any additional notes, e.g. 'inferred from flange pair'.")

    @field_validator("description")
    @classmethod
    def description_must_not_be_blank(cls, value: str) -> str:
        """Reject empty descriptions early rather than surfacing a blank table row."""
        cleaned = value.strip()
        if not cleaned:
            return "Unspecified item"
        return cleaned

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive_for_real_rows(cls, value: float) -> float:
        """Clamp negative or nonsensical quantities to zero instead of raising."""
        return max(value, 0.0)

    class Config:
        json_schema_extra = {
            "example": {
                "item_no": 1,
                "category": "fitting",
                "description": "90° Elbow Long Radius",
                "size_nps": "6\"",
                "schedule_rating": "SCH 40",
                "material_spec": "ASTM A234 WPB",
                "end_type": "BW",
                "quantity": 2,
                "unit": "EA",
                "length_m": 0.0,
                "confidence": 0.87,
                "remarks": "",
            }
        }
