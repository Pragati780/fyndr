import { SearchX } from "lucide-react";
import OccurrenceCard from "./OccurrenceCard.jsx";

/**
 * Renders ONLY the matched occurrences passed in — this component has no
 * "show all detections" fallback by design. An empty `occurrences` array
 * means genuinely no match, and is rendered as such.
 */
export default function OccurrenceList({ occurrences, activeOccurrenceId, onJumpTo }) {
  if (!occurrences) return null;

  if (occurrences.length === 0) {
    return (
      <div className="card flex flex-col items-center gap-2 p-10 text-center">
        <SearchX className="h-8 w-8 text-slate-600" />
        <p className="text-sm font-semibold text-slate-300">No matching occurrences found</p>
        <p className="text-xs text-slate-500">Try a different color/vehicle combination.</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {occurrences.map((occurrence) => (
        <OccurrenceCard
          key={occurrence.occurrence_id}
          occurrence={occurrence}
          isActive={occurrence.occurrence_id === activeOccurrenceId}
          onJumpTo={onJumpTo}
        />
      ))}
    </div>
  );
}
