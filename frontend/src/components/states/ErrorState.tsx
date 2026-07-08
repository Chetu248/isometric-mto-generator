"use client";

/**
 * Error state: shown when extraction fails outright (AppState phase "error").
 *
 * Per the design direction, errors don't apologize and are never vague —
 * this surfaces the exact `error_code` and `message` from the backend's
 * `ErrorResponse`, plus a single clear way forward (retry).
 */

import { AlertTriangle, RotateCcw } from "lucide-react";
import type { ErrorResponse } from "@/lib/types";

interface ErrorStateProps {
  error: ErrorResponse;
  fileName: string;
  onRetry: () => void;
}

export function ErrorState({ error, fileName, onRetry }: ErrorStateProps) {
  return (
    <div className="mx-auto flex w-full max-w-xl flex-col items-center py-16 text-center animate-fade-in">
      <div className="flex h-16 w-16 items-center justify-center rounded-full border border-signal-red/40 bg-signal-red/10">
        <AlertTriangle className="h-7 w-7 text-signal-red" aria-hidden="true" />
      </div>

      <h2 className="mt-6 font-display text-xl font-medium text-paper">Extraction failed</h2>

      <p className="mt-1.5 max-w-full truncate text-sm text-paper-dim" title={fileName}>
        {fileName}
      </p>

      <div className="mt-5 w-full rounded-lg border border-signal-red/30 bg-blueprint-900 px-4 py-3 text-left">
        <span className="inline-block rounded bg-signal-red/15 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wide text-signal-red">
          {error.error_code}
        </span>
        <p className="mt-2 text-sm text-paper-dim">{error.message}</p>
      </div>

      <button
        type="button"
        onClick={onRetry}
        className="mt-6 inline-flex items-center gap-2 rounded-lg border border-blueprint-600 bg-blueprint-900 px-4 py-2.5 text-sm font-medium text-paper transition-colors hover:border-linework-dim hover:bg-blueprint-800"
      >
        <RotateCcw className="h-4 w-4" aria-hidden="true" />
        Try another file
      </button>
    </div>
  );
}
