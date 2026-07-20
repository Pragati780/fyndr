import { CheckCircle2, Cpu, Layers, ListTree } from "lucide-react";
import Spinner from "../common/Spinner.jsx";

/**
 * Shows upload progress, then indexing progress/result stats once the video
 * has been registered on the backend.
 */
export default function IndexingStatusCard({ uploadProgress, isIndexing, indexResult }) {
  return (
    <div className="card space-y-4 p-5">
      {uploadProgress !== null && uploadProgress < 100 && (
        <div>
          <div className="mb-1.5 flex justify-between text-xs text-slate-400">
            <span>Uploading…</span>
            <span>{uploadProgress}%</span>
          </div>
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-ink-700">
            <div
              className="h-full rounded-full bg-accent-500 transition-all duration-150"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
        </div>
      )}

      {isIndexing && (
        <Spinner label="Running detection, tracking & attribute extraction — this can take a while for longer videos…" />
      )}

      {indexResult && (
        <div>
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-emerald-400">
            <CheckCircle2 className="h-4 w-4" />
            Indexing complete
          </div>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Stat icon={Cpu} label="Detections" value={indexResult.total_detections} />
            <Stat icon={Layers} label="Tracks" value={indexResult.total_tracks} />
            <Stat icon={ListTree} label="Occurrences" value={indexResult.total_occurrences} />
            <Stat label="Processing" value={`${indexResult.processing_time_sec.toFixed(2)}s`} />
          </div>
        </div>
      )}
    </div>
  );
}

function Stat({ icon: Icon, label, value }) {
  return (
    <div className="rounded-xl border border-ink-700 bg-ink-850/60 p-3">
      <div className="mb-1 flex items-center gap-1.5 text-[11px] uppercase tracking-wide text-slate-500">
        {Icon && <Icon className="h-3.5 w-3.5 text-accent-400" />}
        {label}
      </div>
      <p className="text-lg font-bold text-white">{value}</p>
    </div>
  );
}
