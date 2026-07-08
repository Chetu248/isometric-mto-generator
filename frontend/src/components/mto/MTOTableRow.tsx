/**
 * Single MTO table row.
 *
 * Renders all 12 required columns for one `MTOItem`, using mono type for
 * numeric/technical fields and the shared category/confidence badge
 * styling for consistent visual grouping across rows.
 */

import type { MTOItem } from "@/lib/types";
import { CATEGORY_LABELS } from "@/lib/types";
import { CATEGORY_BADGE_CLASSES, formatLengthMetres, formatQuantity, truncate } from "@/lib/formatters";
import { ConfidenceBadge } from "./ConfidenceBadge";

interface MTOTableRowProps {
  item: MTOItem;
}

function Cell({ children, mono = false }: { children: React.ReactNode; mono?: boolean }) {
  return (
    <td className={`whitespace-nowrap px-3 py-2.5 text-sm text-paper-dim ${mono ? "font-mono" : ""}`}>
      {children}
    </td>
  );
}

export function MTOTableRow({ item }: MTOTableRowProps) {
  const isPipe = item.category === "pipe";

  return (
    <tr className="border-b border-blueprint-800/70 transition-colors hover:bg-blueprint-900/50">
      <Cell mono>{item.item_no}</Cell>

      <td className="whitespace-nowrap px-3 py-2.5">
        <span
          className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${CATEGORY_BADGE_CLASSES[item.category]}`}
        >
          {CATEGORY_LABELS[item.category]}
        </span>
      </td>

      <td className="max-w-xs px-3 py-2.5 text-sm text-paper" title={item.description}>
        {item.description}
      </td>

      <Cell mono>{item.size_nps || "—"}</Cell>
      <Cell mono>{item.schedule_rating || "—"}</Cell>
      <Cell>{item.material_spec || "—"}</Cell>
      <Cell mono>{item.end_type || "—"}</Cell>
      <Cell mono>{formatQuantity(item.quantity)}</Cell>
      <Cell mono>{item.unit}</Cell>
      <Cell mono>{isPipe ? formatLengthMetres(item.length_m) : "—"}</Cell>

      <td className="whitespace-nowrap px-3 py-2.5">
        <ConfidenceBadge confidence={item.confidence} />
      </td>

      <td
        className="max-w-[16rem] truncate px-3 py-2.5 text-sm text-paper-faint"
        title={item.remarks || undefined}
      >
        {item.remarks ? truncate(item.remarks, 60) : "—"}
      </td>
    </tr>
  );
}
