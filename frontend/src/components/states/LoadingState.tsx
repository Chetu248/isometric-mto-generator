"use client";

/**
 * Loading state: covers both AppState phases that occur between file
 * selection and a final result:
 *   - "uploading": real progress bar driven by XHR upload events
 *   - "processing": indeterminate — the server has the file and is
 *     running Gemini/mock extraction + post-processing, which has no
 *     discrete progress signal
 */

import { FileScan, UploadCloud } from "lucide-react";

interface LoadingStateProps {
  phase: "uploading" | "processing";
  progress?: number;
  fileName: string;
}

export function LoadingState({ phase, progress = 0, fileName }: LoadingStateProps) {
  const isUploading = phase === "uploading";

  return (
    <div className="mx-auto flex w-full max-w-xl flex-col items-center py-16 text-center animate-fade-in">
      <div className="relative flex h-20 w-20 items-center justify-center">
        {!isUploading && (
          <>
            <span className="absolute inline-flex h-full w-full rounded-full border border-linework animate-pulse-ring" />
            <span
              className="absolute inline-flex h-full w-full rounded-full border border-linework animate-pulse-ring"
              style={{ animationDelay: "0.5s" }}
            />
          </>
        )}
        <div className="relative flex h-16 w-16 items-center justify-center rounded-full border border-blueprint-600 bg-blueprint-900">
          {isUploading ? (
            <UploadCloud className="h-7 w-7 text-linework-dim" aria-hidden="true" />
          ) : (
            <FileScan className="h-7 w-7 text-linework-dim" aria-hidden="true" />
          )}
        </div>
      </div>

      <h2 className="mt-6 font-display text-xl font-medium text-paper">
        {isUploading ? "Uploading drawing…" : "Reading the drawing…"}
      </h2>

      <p className="mt-1.5 truncate max-w-full text-sm text-paper-dim" title={fileName}>
        {fileName}
      </p>

      {isUploading ? (
        <div className="mt-6 w-full max-w-xs">
          <div className="h-2 w-full overflow-hidden rounded-full bg-blueprint-800">
            <div
              className="h-full rounded-full bg-linework transition-all duration-200 ease-out"
              style={{ width: `${Math.min(Math.max(progress, 0), 100)}%` }}
              role="progressbar"
              aria-valuenow={progress}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="Upload progress"
            />
          </div>
          <p className="mt-2 font-mono text-xs text-paper-faint">{progress}%</p>
        </div>
      ) : (
        <p className="mt-2 max-w-sm text-sm text-paper-faint">
          Identifying pipe runs, fittings, flanges, valves, and welds. This usually takes a few
          seconds.
        </p>
      )}
    </div>
  );
}
