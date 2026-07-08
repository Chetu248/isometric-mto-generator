"use client";

/**
 * Drag-and-drop file uploader.
 *
 * Purely presentational + interaction logic — it does not call the API
 * itself. On a valid file selection it calls `onFileSelected`, and the
 * parent (`app/page.tsx` via `useExtract`) owns what happens next. This
 * keeps upload UI concerns separate from the upload/extraction state
 * machine.
 */

import { useCallback, useRef, useState } from "react";
import { FileUp, FileWarning } from "lucide-react";

const ACCEPTED_EXTENSIONS = [".png", ".jpg", ".jpeg", ".pdf"];
const ACCEPTED_MIME_TYPES = ["image/png", "image/jpeg", "application/pdf"];
const MAX_SIZE_BYTES = 20 * 1024 * 1024; // 20 MB, mirrors backend MAX_UPLOAD_SIZE_MB default

interface DropzoneUploaderProps {
  onFileSelected: (file: File) => void;
  disabled?: boolean;
}

function getExtension(filename: string): string {
  const dotIndex = filename.lastIndexOf(".");
  return dotIndex === -1 ? "" : filename.slice(dotIndex).toLowerCase();
}

function isAcceptedFile(file: File): boolean {
  const extension = getExtension(file.name);
  const extensionOk = ACCEPTED_EXTENSIONS.includes(extension);
  // Some browsers/OSes report an empty or unexpected content-type for
  // certain files, so extension is treated as authoritative and MIME
  // type only used to *further* validate when it is present.
  const mimeOk = !file.type || ACCEPTED_MIME_TYPES.includes(file.type);
  return extensionOk && mimeOk;
}

export function DropzoneUploader({ onFileSelected, disabled = false }: DropzoneUploaderProps) {
  const [isDragActive, setIsDragActive] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(
    (file: File) => {
      setValidationError(null);

      if (!isAcceptedFile(file)) {
        setValidationError(
          `"${file.name}" isn't a supported file type. Upload a PNG, JPG, or PDF drawing.`,
        );
        return;
      }

      if (file.size > MAX_SIZE_BYTES) {
        setValidationError(
          `"${file.name}" is larger than the 20 MB limit. Try a smaller file or a lower-resolution scan.`,
        );
        return;
      }

      onFileSelected(file);
    },
    [onFileSelected],
  );

  const handleDrop = useCallback(
    (event: React.DragEvent<HTMLDivElement>) => {
      event.preventDefault();
      setIsDragActive(false);
      if (disabled) return;

      const file = event.dataTransfer.files?.[0];
      if (file) handleFile(file);
    },
    [disabled, handleFile],
  );

  const handleInputChange = useCallback(
    (event: React.ChangeEvent<HTMLInputElement>) => {
      const file = event.target.files?.[0];
      if (file) handleFile(file);
      // Reset the input so selecting the same file again re-triggers onChange.
      event.target.value = "";
    },
    [handleFile],
  );

  return (
    <div className="w-full">
      <div
        role="button"
        tabIndex={disabled ? -1 : 0}
        aria-disabled={disabled}
        onClick={() => !disabled && inputRef.current?.click()}
        onKeyDown={(event) => {
          if (!disabled && (event.key === "Enter" || event.key === " ")) {
            event.preventDefault();
            inputRef.current?.click();
          }
        }}
        onDragOver={(event) => {
          event.preventDefault();
          if (!disabled) setIsDragActive(true);
        }}
        onDragLeave={() => setIsDragActive(false)}
        onDrop={handleDrop}
        className={`
          registration-marks group relative flex w-full cursor-pointer flex-col items-center
          justify-center gap-4 rounded-panel border-2 border-dashed px-8 py-16 text-center
          transition-colors duration-200
          ${
            isDragActive
              ? "border-linework bg-linework/5"
              : "border-blueprint-600 bg-blueprint-900/50 hover:border-linework-dim hover:bg-blueprint-900"
          }
          ${disabled ? "cursor-not-allowed opacity-50" : ""}
        `}
      >
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPTED_EXTENSIONS.join(",")}
          onChange={handleInputChange}
          disabled={disabled}
          className="sr-only"
          aria-label="Upload isometric drawing"
        />

        <div
          className={`
            flex h-16 w-16 items-center justify-center rounded-full border transition-colors
            ${isDragActive ? "border-linework bg-linework/10" : "border-blueprint-600 bg-blueprint-800"}
          `}
        >
          <FileUp
            className={`h-7 w-7 transition-colors ${isDragActive ? "text-linework" : "text-paper-dim group-hover:text-linework-dim"}`}
            aria-hidden="true"
          />
        </div>

        <div className="space-y-1.5">
          <p className="font-display text-lg font-medium text-paper">
            {isDragActive ? "Drop the drawing here" : "Drag & drop your isometric drawing"}
          </p>
          <p className="text-sm text-paper-dim">
            or <span className="text-linework-dim underline underline-offset-2">browse files</span> — PNG,
            JPG, or PDF, up to 20 MB
          </p>
        </div>
      </div>

      {validationError && (
        <div
          role="alert"
          className="mt-3 flex items-start gap-2 rounded-lg border border-signal-red/30 bg-signal-red/10 px-4 py-3 text-sm text-signal-red animate-fade-in"
        >
          <FileWarning className="mt-0.5 h-4 w-4 flex-shrink-0" aria-hidden="true" />
          <span>{validationError}</span>
        </div>
      )}
    </div>
  );
}
