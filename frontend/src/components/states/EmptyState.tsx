"use client";

/**
 * Empty state: shown when no drawing has been uploaded yet (AppState phase "idle").
 *
 * Per the design direction, an empty screen is an invitation to act, not
 * a placeholder — so this leads with a clear single action (the
 * dropzone) framed by a short explanation of what the tool does and what
 * it produces, rather than decorative filler.
 */

import { DropzoneUploader } from "@/components/upload/DropzoneUploader";
import { Ruler, Layers, FileSpreadsheet } from "lucide-react";

interface EmptyStateProps {
  onFileSelected: (file: File) => void;
}

const PIPELINE_STEPS: { icon: typeof Ruler; label: string }[] = [
  { icon: Layers, label: "Reads the drawing" },
  { icon: Ruler, label: "Itemizes every component" },
  { icon: FileSpreadsheet, label: "Builds a validated MTO" },
];

export function EmptyState({ onFileSelected }: EmptyStateProps) {
  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col items-center py-10 text-center animate-fade-in">
      <span className="mb-4 inline-flex items-center gap-2 rounded-full border border-blueprint-600 bg-blueprint-900 px-3 py-1 font-mono text-xs uppercase tracking-wider text-linework-dim">
        <span aria-hidden="true">⊹</span> New Extraction
      </span>

      <h1 className="font-display text-3xl font-semibold text-paper sm:text-4xl">
        Turn an isometric drawing into a Material Take Off
      </h1>

      <p className="mt-3 max-w-xl text-balance text-paper-dim">
        Upload a piping isometric and Gemini Vision reads the title block, pipe runs, fittings,
        flanges, valves, and welds — then hands back a validated, exportable MTO.
      </p>

      <div className="mt-8 w-full">
        <DropzoneUploader onFileSelected={onFileSelected} />
      </div>

      <dl className="mt-10 grid w-full grid-cols-1 gap-3 sm:grid-cols-3">
        {PIPELINE_STEPS.map(({ icon: Icon, label }, index) => (
          <div
            key={label}
            className="flex items-center gap-3 rounded-lg border border-blueprint-800 bg-blueprint-900/60 px-4 py-3 text-left"
          >
            <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-blueprint-800 font-mono text-xs text-linework-dim">
              {index + 1}
            </div>
            <div className="flex items-center gap-2">
              <Icon className="h-4 w-4 flex-shrink-0 text-paper-faint" aria-hidden="true" />
              <dt className="sr-only">Step {index + 1}</dt>
              <dd className="text-sm text-paper-dim">{label}</dd>
            </div>
          </div>
        ))}
      </dl>
    </div>
  );
}
