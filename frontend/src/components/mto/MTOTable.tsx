"use client";

/**
 * Full Material Take Off table (below the preview/summary columns).
 *
 * Renders a sortable, horizontally-scrollable table using the column
 * definitions from `MTO_TABLE_COLUMNS` so header order always matches
 * `MTOTableRow`'s cell order without duplicating the column list.
 */

import { useMemo, useState } from "react";
import { ChevronDown, ChevronUp, ChevronsUpDown } from "lucide-react";
import { MTO_TABLE_COLUMNS, type MTOItem } from "@/lib/types";
import { MTOTableRow } from "./MTOTableRow";

interface MTOTableProps {
  items: MTOItem[];
}

type SortDirection = "asc" | "desc";

const NUMERIC_COLUMNS = new Set<keyof MTOItem>(["item_no", "quantity", "length_m", "confidence"]);

function compareItems(a: MTOItem, b: MTOItem, key: keyof MTOItem, direction: SortDirection): number {
  const aValue = a[key];
  const bValue = b[key];

  let result: number;
  if (NUMERIC_COLUMNS.has(key)) {
    result = Number(aValue) - Number(bValue);
  } else {
    result = String(aValue).localeCompare(String(bValue));
  }

  return direction === "asc" ? result : -result;
}

export function MTOTable({ items }: MTOTableProps) {
  const [sortKey, setSortKey] = useState<keyof MTOItem>("item_no");
  const [sortDirection, setSortDirection] = useState<SortDirection>("asc");

  const sortedItems = useMemo(
    () => [...items].sort((a, b) => compareItems(a, b, sortKey, sortDirection)),
    [items, sortKey, sortDirection],
  );

  function handleSort(key: keyof MTOItem) {
    if (key === sortKey) {
      setSortDirection((prev) => (prev === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDirection("asc");
    }
  }

  return (
    <div>
      <div className="mb-3 flex items-center justify-between">
        <h2 className="font-display text-sm font-semibold uppercase tracking-wide text-paper-dim">
          Material Take Off
        </h2>
        <span className="font-mono text-xs text-paper-faint">
          {items.length} item{items.length === 1 ? "" : "s"}
        </span>
      </div>

      <div className="overflow-x-auto rounded-panel border border-blueprint-800 bg-blueprint-900/40 shadow-panel">
        <table className="w-full min-w-[1100px] border-collapse text-left">
          <thead className="sticky top-0 z-10 bg-blueprint-900">
            <tr className="border-b border-blueprint-700">
              {MTO_TABLE_COLUMNS.map((column) => {
                const isActive = sortKey === column.key;
                return (
                  <th
                    key={column.key}
                    scope="col"
                    className="whitespace-nowrap px-3 py-2.5 text-xs font-semibold uppercase tracking-wide text-paper-dim"
                  >
                    <button
                      type="button"
                      onClick={() => handleSort(column.key)}
                      className="flex items-center gap-1 hover:text-linework-dim"
                    >
                      {column.label}
                      {isActive ? (
                        sortDirection === "asc" ? (
                          <ChevronUp className="h-3 w-3" aria-hidden="true" />
                        ) : (
                          <ChevronDown className="h-3 w-3" aria-hidden="true" />
                        )
                      ) : (
                        <ChevronsUpDown className="h-3 w-3 text-paper-faint/60" aria-hidden="true" />
                      )}
                    </button>
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            {sortedItems.length > 0 ? (
              sortedItems.map((item) => <MTOTableRow key={item.item_no} item={item} />)
            ) : (
              <tr>
                <td colSpan={MTO_TABLE_COLUMNS.length} className="px-3 py-8 text-center text-sm text-paper-faint">
                  No MTO items were extracted from this drawing.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
