/**
 * Mock mode banner.
 *
 * Rendered by the parent only when `ExtractResponse.mode === "mock"`.
 * Kept as a simple presentational component (no props) so its visibility
 * is always an explicit, obvious decision at the call site rather than
 * hidden inside conditional logic here.
 */

import { FlaskConical } from "lucide-react";

export function MockModeBanner() {
  return (
    <div
      role="status"
      className="flex items-start gap-3 rounded-lg border border-signal-amber/30 bg-signal-amber/10 px-4 py-3 text-sm text-signal-amber"
    >
      <FlaskConical className="mt-0.5 h-4 w-4 flex-shrink-0" aria-hidden="true" />
      <p>
        <span className="font-medium">Mock mode.</span> No Gemini API key is configured, so this
        is a representative sample MTO, not a real extraction from your drawing.
      </p>
    </div>
  );
}
