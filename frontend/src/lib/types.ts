/**
 * TypeScript types mirroring the backend Pydantic models 1:1.
 *
 * These types ARE the frontend/backend API contract. Field names and
 * shapes must stay in sync with:
 *   backend/app/models/drawing_metadata.py
 *   backend/app/models/mto_item.py
 *   backend/app/models/summary.py
 *   backend/app/models/response_models.py
 */

// ---------------------------------------------------------------------------
// Enums
// ---------------------------------------------------------------------------

export type Category =
  | "pipe"
  | "fitting"
  | "flange"
  | "valve"
  | "support"
  | "gasket"
  | "bolt_set"
  | "field_weld"
  | "other";

export type Unit = "EA" | "M";

export type ExtractionMode = "gemini" | "mock";

// ---------------------------------------------------------------------------
// Domain models
// ---------------------------------------------------------------------------

/** Mirrors backend `DrawingMetadata`. */
export interface DrawingMetadata {
  line_number: string;
  drawing_number: string;
  revision: string;
  material_class: string;
  nominal_pipe_size: string;
}

/**
 * Mirrors backend `MTOItem`.
 *
 * Field order here matches the required MTO table column order exactly:
 * item_no, category, description, size_nps, schedule_rating,
 * material_spec, end_type, quantity, unit, length_m, confidence, remarks.
 */
export interface MTOItem {
  item_no: number;
  category: Category;
  description: string;
  size_nps: string;
  schedule_rating: string;
  material_spec: string;
  end_type: string;
  quantity: number;
  unit: Unit;
  length_m: number;
  confidence: number;
  remarks: string;
}

/** Mirrors backend `MTOSummary`. Field names map 1:1 to the six summary cards. */
export interface MTOSummary {
  pipe_length_m: number;
  fittings_count: number;
  flanges_count: number;
  valves_count: number;
  bolt_sets_count: number;
  gaskets_count: number;
}

// ---------------------------------------------------------------------------
// Top-level API response shapes
// ---------------------------------------------------------------------------

/** Mirrors backend `ExtractResponse`. Successful body of POST /api/extract. */
export interface ExtractResponse {
  status: "success";
  mode: ExtractionMode;
  drawing_metadata: DrawingMetadata;
  mto_items: MTOItem[];
  summary: MTOSummary;
  file_id: string;
  warnings: string[];
}

/** Mirrors backend `ErrorResponse`. Body of any handled 4xx/5xx error. */
export interface ErrorResponse {
  status: "error";
  error_code: string;
  message: string;
}

/** Mirrors backend `HealthResponse`. Body of GET /api/health. */
export interface HealthResponse {
  status: "ok";
  gemini_configured: boolean;
  version: string;
}

// ---------------------------------------------------------------------------
// Frontend-only helper types
// ---------------------------------------------------------------------------

/** Discriminated union representing the overall page state machine. */
export type AppState =
  | { phase: "idle" }
  | { phase: "uploading"; progress: number; fileName: string }
  | { phase: "processing"; fileName: string }
  | { phase: "success"; result: ExtractResponse; previewUrl: string; fileName: string }
  | { phase: "error"; error: ErrorResponse; fileName: string };

/** The exact column keys/order for the MTO table, used by MTOTable to render headers generically. */
export const MTO_TABLE_COLUMNS: { key: keyof MTOItem; label: string }[] = [
  { key: "item_no", label: "Item No." },
  { key: "category", label: "Category" },
  { key: "description", label: "Description" },
  { key: "size_nps", label: "Size (NPS)" },
  { key: "schedule_rating", label: "Schedule / Rating" },
  { key: "material_spec", label: "Material Spec" },
  { key: "end_type", label: "End Type" },
  { key: "quantity", label: "Quantity" },
  { key: "unit", label: "Unit" },
  { key: "length_m", label: "Length (m)" },
  { key: "confidence", label: "Confidence" },
  { key: "remarks", label: "Remarks" },
];

/** Category display labels used across summary cards and table badges. */
export const CATEGORY_LABELS: Record<Category, string> = {
  pipe: "Pipe",
  fitting: "Fitting",
  flange: "Flange",
  valve: "Valve",
  support: "Support",
  gasket: "Gasket",
  bolt_set: "Bolt Set",
  field_weld: "Field Weld",
  other: "Other",
};
