/**
 * Summary cards grid (right column of the results layout).
 *
 * Maps the backend's `MTOSummary` object directly onto the six required
 * cards: Pipe Length, Fittings, Flanges, Valves, Bolt Sets, Gaskets.
 */

import { Ruler, GitMerge, Disc, SlidersHorizontal, Bolt, CircleDot } from "lucide-react";
import type { MTOSummary } from "@/lib/types";
import { formatLengthMetres } from "@/lib/formatters";
import { SummaryCard } from "./SummaryCard";

interface SummaryCardsProps {
  summary: MTOSummary;
}

export function SummaryCards({ summary }: SummaryCardsProps) {
  return (
    <div>
      <h2 className="mb-3 font-display text-sm font-semibold uppercase tracking-wide text-paper-dim">
        Summary
      </h2>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-2 xl:grid-cols-3">
        <SummaryCard
          icon={Ruler}
          label="Pipe Length"
          value={formatLengthMetres(summary.pipe_length_m).split(" ")[0]}
          unit="m"
        />
        <SummaryCard icon={GitMerge} label="Fittings" value={String(summary.fittings_count)} />
        <SummaryCard icon={Disc} label="Flanges" value={String(summary.flanges_count)} />
        <SummaryCard
          icon={SlidersHorizontal}
          label="Valves"
          value={String(summary.valves_count)}
        />
        <SummaryCard icon={Bolt} label="Bolt Sets" value={String(summary.bolt_sets_count)} />
        <SummaryCard icon={CircleDot} label="Gaskets" value={String(summary.gaskets_count)} />
      </div>
    </div>
  );
}
