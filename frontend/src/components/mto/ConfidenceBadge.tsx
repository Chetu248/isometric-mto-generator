/**
 * Confidence badge: displays a single MTO item's confidence score as a
 * color-coded percentage pill (green/amber/red per `getConfidenceTier`).
 */

import { CONFIDENCE_TIER_CLASSES, formatConfidencePercent, getConfidenceTier } from "@/lib/formatters";

interface ConfidenceBadgeProps {
  confidence: number;
}

export function ConfidenceBadge({ confidence }: ConfidenceBadgeProps) {
  const tier = getConfidenceTier(confidence);

  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 font-mono text-xs font-medium ${CONFIDENCE_TIER_CLASSES[tier]}`}
      title={`Confidence: ${formatConfidencePercent(confidence)} (${tier})`}
    >
      {formatConfidencePercent(confidence)}
    </span>
  );
}
