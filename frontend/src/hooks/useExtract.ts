"use client";

/**
 * Core state machine hook driving the upload -> extract -> result flow.
 *
 * Owns the `AppState` discriminated union (idle -> uploading -> processing
 * -> success | error) so `app/page.tsx` stays a thin orchestrator that
 * just renders whichever state it's given, rather than juggling multiple
 * independent `useState` calls.
 */

import { useCallback, useRef, useState } from "react";
import { ApiError, extractDrawing } from "@/lib/api";
import type { AppState, ErrorResponse } from "@/lib/types";

interface UseExtractResult {
  state: AppState;
  /** Begin uploading and extracting the given file. */
  upload: (file: File) => Promise<void>;
  /** Reset back to the idle state, revoking any preview object URL. */
  reset: () => void;
}

export function useExtract(): UseExtractResult {
  const [state, setState] = useState<AppState>({ phase: "idle" });

  // Tracks the current blob preview URL so it can be revoked on reset/replace,
  // avoiding memory leaks from accumulated object URLs across uploads.
  const previewUrlRef = useRef<string | null>(null);

  const revokePreviewUrl = useCallback(() => {
    if (previewUrlRef.current) {
      URL.revokeObjectURL(previewUrlRef.current);
      previewUrlRef.current = null;
    }
  }, []);

  const reset = useCallback(() => {
    revokePreviewUrl();
    setState({ phase: "idle" });
  }, [revokePreviewUrl]);

  const upload = useCallback(
    async (file: File) => {
      revokePreviewUrl();
      const previewUrl = URL.createObjectURL(file);
      previewUrlRef.current = previewUrl;

      setState({ phase: "uploading", progress: 0, fileName: file.name });

      try {
        const result = await extractDrawing(file, (progress) => {
          if (progress >= 100) {
            // Upload finished; server is now running the extraction
            // pipeline (Gemini/mock + post-processing), which has no
            // discrete progress signal, so we switch to "processing".
            setState({ phase: "processing", fileName: file.name });
          } else {
            setState({ phase: "uploading", progress, fileName: file.name });
          }
        });

        setState({ phase: "success", result, previewUrl, fileName: file.name });
      } catch (err) {
        const errorResponse: ErrorResponse =
          err instanceof ApiError
            ? { status: "error", error_code: err.errorCode, message: err.message }
            : {
                status: "error",
                error_code: "NETWORK_ERROR",
                message: err instanceof Error ? err.message : "An unexpected error occurred.",
              };

        setState({ phase: "error", error: errorResponse, fileName: file.name });
      }
    },
    [revokePreviewUrl],
  );

  return { state, upload, reset };
}
