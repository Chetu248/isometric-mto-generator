"use client";

/**
 * Drawing preview panel (left column of the results layout).
 *
 * Renders the uploaded file as it actually is: an <img> for PNG/JPG, or
 * an <iframe> for PDF (browsers render PDFs natively inside an iframe/
 * embed, whereas <img> cannot display them). Wrapped in the
 * `registration-marks` signature styling to read as a drafting "viewport"
 * rather than a generic image card.
 */

import { ExternalLink } from "lucide-react";

interface DrawingPreviewProps {
  previewUrl: string;
  fileName: string;
}

function isPdf(fileName: string): boolean {
  return fileName.toLowerCase().endsWith(".pdf");
}

export function DrawingPreview({ previewUrl, fileName }: DrawingPreviewProps) {
  const pdf = isPdf(fileName);

  return (
    <div className="flex h-full flex-col">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="font-display text-sm font-semibold uppercase tracking-wide text-paper-dim">
          Drawing Preview
        </h2>
        <a
          href={previewUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-1.5 font-mono text-xs text-linework-dim hover:text-linework"
        >
          Open original
          <ExternalLink className="h-3 w-3" aria-hidden="true" />
        </a>
      </div>

      <div className="registration-marks relative flex min-h-[320px] flex-1 items-center justify-center overflow-hidden rounded-panel border border-blueprint-800 bg-blueprint-900/60 shadow-panel">
        {pdf ? (
          <iframe
            src={previewUrl}
            title={`Preview of ${fileName}`}
            className="h-full min-h-[420px] w-full rounded-panel"
          />
        ) : (
          // eslint-disable-next-line @next/next/no-img-element -- object URL, not a static asset Next can optimize
          <img
            src={previewUrl}
            alt={`Uploaded isometric drawing: ${fileName}`}
            className="max-h-[600px] w-full object-contain p-2"
          />
        )}
      </div>

      <p className="mt-2 truncate font-mono text-xs text-paper-faint" title={fileName}>
        {fileName}
      </p>
    </div>
  );
}
