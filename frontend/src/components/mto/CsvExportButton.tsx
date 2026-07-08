/**
 * CSV export button.
 *
 * A plain anchor tag pointing at `GET /api/export/csv?file_id=...` is
 * sufficient — the backend sets `Content-Disposition: attachment`, so
 * the browser downloads the file natively without any JS-driven blob
 * handling required here.
 */

import { Download } from "lucide-react";
import { getExportCsvUrl } from "@/lib/api";

interface CsvExportButtonProps {
  fileId: string;
}

export function CsvExportButton({ fileId }: CsvExportButtonProps) {
  return (
    <a
      href={getExportCsvUrl(fileId)}
      className="inline-flex items-center gap-2 rounded-lg border border-linework/30 bg-linework/10 px-4 py-2 text-sm font-medium text-linework-dim transition-colors hover:border-linework/50 hover:bg-linework/15 hover:text-linework"
    >
      <Download className="h-4 w-4" aria-hidden="true" />
      Export CSV
    </a>
  );
}
