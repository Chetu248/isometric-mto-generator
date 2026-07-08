/**
 * API client for the FastAPI backend.
 *
 * Centralizes all network calls so components never construct fetch/XHR
 * calls directly. Uses `XMLHttpRequest` (not `fetch`) specifically for
 * `extractDrawing`, since `fetch` has no native upload-progress event —
 * and the assignment explicitly requires an upload progress bar.
 */

import type { ErrorResponse, ExtractResponse, HealthResponse } from "./types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ?? "http://localhost:8000";

/**
 * Thrown for any handled API error (4xx/5xx with a structured
 * `ErrorResponse` body). Components can catch this and read `.errorCode`
 * / `.message` directly instead of re-parsing the response.
 */
export class ApiError extends Error {
  public readonly errorCode: string;
  public readonly statusCode: number;

  constructor(body: ErrorResponse, statusCode: number) {
    super(body.message);
    this.name = "ApiError";
    this.errorCode = body.error_code;
    this.statusCode = statusCode;
  }
}

/**
 * Upload a drawing file and run it through the full extraction pipeline.
 *
 * @param file - The PNG, JPG, or PDF file to upload.
 * @param onProgress - Called with upload percentage (0-100) as the file
 *   streams to the server. Progress only tracks the upload itself, not
 *   server-side processing time (which has no discrete progress signal).
 */
export function extractDrawing(
  file: File,
  onProgress?: (percent: number) => void,
): Promise<ExtractResponse> {
  return new Promise((resolve, reject) => {
    const formData = new FormData();
    formData.append("file", file);

    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE_URL}/api/extract`, true);

    if (onProgress) {
      xhr.upload.onprogress = (event) => {
        if (event.lengthComputable) {
          const percent = Math.round((event.loaded / event.total) * 100);
          onProgress(percent);
        }
      };
    }

    xhr.onload = () => {
      let parsed: unknown;
      try {
        parsed = JSON.parse(xhr.responseText);
      } catch {
        reject(new Error(`Server returned an unreadable response (status ${xhr.status}).`));
        return;
      }

      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(parsed as ExtractResponse);
      } else {
        reject(new ApiError(parsed as ErrorResponse, xhr.status));
      }
    };

    xhr.onerror = () => {
      reject(new Error("Network error: could not reach the backend. Is it running?"));
    };

    xhr.ontimeout = () => {
      reject(new Error("The request timed out while uploading or processing the drawing."));
    };

    // Generous timeout: Gemini Vision calls plus PDF conversion can take a
    // while on larger drawings; this is intentionally longer than the
    // backend's own Gemini timeout so the backend's mock-mode fallback
    // always has a chance to resolve first.
    xhr.timeout = 90_000;

    xhr.send(formData);
  });
}

/**
 * Build the download URL for a previously extracted MTO's CSV export.
 * Intended to be used directly as an `<a href>` or `window.location`
 * target so the browser handles the file download natively.
 */
export function getExportCsvUrl(fileId: string): string {
  return `${API_BASE_URL}/api/export/csv?file_id=${encodeURIComponent(fileId)}`;
}

/** Check backend health and whether it's running with a real Gemini key or in mock mode. */
export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/api/health`);

  if (!response.ok) {
    throw new Error(`Health check failed with status ${response.status}.`);
  }

  return (await response.json()) as HealthResponse;
}
