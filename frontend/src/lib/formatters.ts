/**
 * Formatting and display helpers shared across components.
 *
 * Keeping these here (rather than inline in components) means the
 * confidence thresholds and category color mapping are defined exactly
 * once and stay visually consistent between the MTO table and any other
 * place they might be reused.
 */

import type { Category } from "./types";

// ---------------------------------------------------------------------------
// Confidence formatting
// ---------------------------------------------------------------------------

export type ConfidenceTier = "high" | "medium" | "low";

/**
 * Bucket a raw 0.0-1.0 confidence score into a display tier.
 *   high:   >= 0.75  (green)
 *   medium: 0.5-0.74 (amber)
 *   low:    < 0.5    (red)
 */
export function getConfidenceTier(confidence: number): ConfidenceTier {
  if (confidence >= 0.75) return "high";
  if (confidence >= 0.5) return "medium";
  return "low";
}

/** Format a 0.0-1.0 confidence score as a percentage string, e.g. 0.873 -> "87%". */
export function formatConfidencePercent(confidence: number): string {
  return `${Math.round(confidence * 100)}%`;
}

/** Tailwind classes for a confidence badge, keyed by tier. */
export const CONFIDENCE_TIER_CLASSES: Record<ConfidenceTier, string> = {
  high: "bg-emerald-50 text-emerald-700 ring-1 ring-inset ring-emerald-600/20",
  medium: "bg-amber-50 text-amber-700 ring-1 ring-inset ring-amber-600/20",
  low: "bg-rose-50 text-rose-700 ring-1 ring-inset ring-rose-600/20",
};

// ---------------------------------------------------------------------------
// Number / length formatting
// ---------------------------------------------------------------------------

/** Format a length in metres with a fixed 2 decimal places, e.g. 42.5 -> "42.50 m". */
export function formatLengthMetres(lengthM: number): string {
  return `${lengthM.toFixed(2)} m`;
}

/** Format a plain quantity, trimming unnecessary trailing zeros (e.g. 4.0 -> "4", 4.5 -> "4.5"). */
export function formatQuantity(quantity: number): string {
  return Number.isInteger(quantity) ? quantity.toString() : quantity.toFixed(2);
}

/** Format a byte count as a human-readable string, e.g. 2_500_000 -> "2.4 MB". Mirrors backend's human_readable_size. */
export function formatFileSize(bytes: number): string {
  const units = ["B", "KB", "MB", "GB"];
  let size = bytes;
  let unitIndex = 0;

  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024;
    unitIndex += 1;
  }

  return `${size.toFixed(1)} ${units[unitIndex]}`;
}

// ---------------------------------------------------------------------------
// Category badge styling
// ---------------------------------------------------------------------------

/** Tailwind classes for category badges shown in the MTO table, keyed by category. */
export const CATEGORY_BADGE_CLASSES: Record<Category, string> = {
  pipe: "bg-sky-50 text-sky-700 ring-1 ring-inset ring-sky-600/20",
  fitting: "bg-violet-50 text-violet-700 ring-1 ring-inset ring-violet-600/20",
  flange: "bg-orange-50 text-orange-700 ring-1 ring-inset ring-orange-600/20",
  valve: "bg-red-50 text-red-700 ring-1 ring-inset ring-red-600/20",
  support: "bg-teal-50 text-teal-700 ring-1 ring-inset ring-teal-600/20",
  gasket: "bg-fuchsia-50 text-fuchsia-700 ring-1 ring-inset ring-fuchsia-600/20",
  bolt_set: "bg-indigo-50 text-indigo-700 ring-1 ring-inset ring-indigo-600/20",
  field_weld: "bg-yellow-50 text-yellow-700 ring-1 ring-inset ring-yellow-600/20",
  other: "bg-slate-100 text-slate-700 ring-1 ring-inset ring-slate-600/20",
};

// ---------------------------------------------------------------------------
// Misc
// ---------------------------------------------------------------------------

/** Truncate a string to a max length, appending an ellipsis if truncated. */
export function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return `${text.slice(0, maxLength - 1)}…`;
}
