/**
 * Single summary card primitive.
 *
 * Presentational only — `SummaryCards.tsx` is responsible for mapping
 * the `MTOSummary` object onto six of these with the right icon/label.
 */

import type { LucideIcon } from "lucide-react";

interface SummaryCardProps {
  icon: LucideIcon;
  label: string;
  value: string;
  unit?: string;
}

export function SummaryCard({ icon: Icon, label, value, unit }: SummaryCardProps) {
  return (
    <div className="flex flex-col justify-between rounded-panel border border-blueprint-800 bg-blueprint-900/60 p-4 shadow-panel transition-colors hover:border-blueprint-600">
      <div className="flex items-center justify-between">
        <span className="font-mono text-[11px] uppercase tracking-wider text-paper-faint">
          {label}
        </span>
        <Icon className="h-4 w-4 text-linework-dim" aria-hidden="true" />
      </div>

      <div className="mt-3 flex items-baseline gap-1.5">
        <span className="font-mono text-2xl font-semibold text-paper">{value}</span>
        {unit && <span className="font-mono text-xs text-paper-faint">{unit}</span>}
      </div>
    </div>
  );
}
