import { Clock, Hash, Gauge, Play } from "lucide-react";
import { cropUrl } from "../../api/videos.js";

/**
 * A single matched occurrence. Never rendered for anything other than an
 * actual match returned by the backend — the parent list is already
 * filtered, this component has no opinion about "all detections".
 */
export default function OccurrenceCard({ occurrence, isActive, onJumpTo }) {
  const image = cropUrl(occurrence.representative_frame);

  return (
    <button
      onClick={() => onJumpTo(occurrence)}
      className={`card group flex w-full gap-4 p-4 text-left transition-all hover:border-accent-600/70
        ${isActive ? "border-accent-500 bg-accent-950/30 shadow-glow" : ""}`}
    >
      <div className="h-20 w-28 shrink-0 overflow-hidden rounded-lg border border-ink-700 bg-ink-800">
        {image ? (
          <img src={image} alt={`${occurrence.vehicle_class} crop`} className="h-full w-full object-cover" />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-[10px] text-slate-600">
            No frame
          </div>
        )}
      </div>

      <div className="min-w-0 flex-1">
        <div className="flex items-center justify-between gap-2">
          <p className="text-sm font-bold text-white">
            Occurrence {occurrence.occurrence_id}
            <span className="ml-2 font-normal text-slate-400">
              {occurrence.attributes.color} {occurrence.vehicle_class}
            </span>
          </p>
          <span className="badge shrink-0 border-accent-700/60 text-accent-300">
            <Gauge className="h-3 w-3" />
            {(occurrence.confidence * 100).toFixed(0)}%
          </span>
        </div>

        <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-400">
          <span className="inline-flex items-center gap-1">
            <Clock className="h-3.5 w-3.5 text-accent-400" />
            {occurrence.start_time} → {occurrence.end_time}
          </span>
          <span>{occurrence.duration}</span>
          <span className="inline-flex items-center gap-1">
            <Hash className="h-3.5 w-3.5" />
            Track {occurrence.track_id}
          </span>
        </div>

        <div className="mt-2 inline-flex items-center gap-1.5 text-xs font-semibold text-accent-400 opacity-80 group-hover:opacity-100">
          <Play className="h-3 w-3" />
          Jump to timestamp
        </div>
      </div>
    </button>
  );
}
