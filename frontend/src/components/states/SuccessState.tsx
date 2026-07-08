"use client";

/**
 * Success state: the main results layout (AppState phase "success").
 *
 * Composes the required layout exactly as specified:
 *   Left: Drawing Preview | Right: Summary Cards
 *   Below: Material Take Off Table + CSV Export
 */

import { Info, RotateCcw } from "lucide-react";
import type { ExtractResponse } from "@/lib/types";
import { DrawingPreview } from "@/components/preview/DrawingPreview";
import { SummaryCards } from "@/components/summary/SummaryCards";
import { MTOTable } from "@/components/mto/MTOTable";
import { CsvExportButton } from "@/components/mto/CsvExportButton";
import { MockModeBanner } from "@/components/layout/MockModeBanner";

interface SuccessStateProps {
  result: ExtractResponse;
  previewUrl: string;
  fileName: string;
  onReset: () => void;
}

const METADATA_FIELDS: { key: keyof ExtractResponse["drawing_metadata"]; label: string }[] = [
  { key: "line_number", label: "Line No." },
  { key: "drawing_number", label: "Drawing No." },
  { key: "revision", label: "Rev." },
  { key: "material_class", label: "Material Class" },
  { key: "nominal_pipe_size", label: "NPS" },
];

// Suppress the generic "no key configured" / "extraction failed" warnings
// from the notes list — MockModeBanner already communicates that clearly.
// Derivation and per-row notes (the genuinely useful detail) still show.
function isRedundantWithBanner(warning: string): boolean {
  return warning.startsWith("No Gemini API key configured") || warning.startsWith("Gemini extraction failed");
}

export function SuccessState({ result, previewUrl, fileName, onReset }: SuccessStateProps) {
  const notableWarnings = result.warnings.filter((w) => !isRedundantWithBanner(w));

  return (
    <div className="animate-fade-in space-y-6">
      {/* Header: title block strip + reset action */}
      <div className="flex flex-wrap items-start justify-between gap-4 rounded-panel border border-blueprint-800 bg-blueprint-900/60 px-5 py-4 shadow-panel">
        <dl className="grid grid-cols-2 gap-x-8 gap-y-2 sm:grid-cols-3 lg:grid-cols-5">
          {METADATA_FIELDS.map(({ key, label }) => (
            <div key={key}>
              <dt className="font-mono text-[10px] uppercase tracking-wider text-paper-faint">
                {label}
              </dt>
              <dd className="mt-0.5 truncate font-mono text-sm text-paper" title={result.drawing_metadata[key]}>
                {result.drawing_metadata[key]}
              </dd>
            </div>
          ))}
        </dl>

        <button
          type="button"
          onClick={onReset}
          className="flex flex-shrink-0 items-center gap-2 rounded-lg border border-blueprint-600 px-3 py-1.5 text-xs font-medium text-paper-dim transition-colors hover:border-linework-dim hover:text-linework-dim"
        >
          <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
          New extraction
        </button>
      </div>

      {result.mode === "mock" && <MockModeBanner />}

      {notableWarnings.length > 0 && (
        <div className="rounded-lg border border-blueprint-700 bg-blueprint-900/60 px-4 py-3">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-paper-dim">
            <Info className="h-3.5 w-3.5 text-linework-dim" aria-hidden="true" />
            Processing notes
          </div>
          <ul className="mt-2 space-y-1">
            {notableWarnings.map((warning, index) => (
              <li key={index} className="text-sm text-paper-faint">
                • {warning}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Main layout: preview (left) + summary cards (right) */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-5">
        <div className="lg:col-span-3">
          <DrawingPreview previewUrl={previewUrl} fileName={fileName} />
        </div>
        <div className="lg:col-span-2">
          <SummaryCards summary={result.summary} />
        </div>
      </div>

      {/* MTO table + export, full width */}
      <div>
        <div className="mb-3 flex justify-end">
          <CsvExportButton fileId={result.file_id} />
        </div>
        <MTOTable items={result.mto_items} />
      </div>
    </div>
  );
}
