import { Car, Layers, ListChecks, Timer } from "lucide-react";

export default function SummaryBar({ result }) {
  if (!result) return null;

  const items = [
    { icon: ListChecks, label: "Matches", value: result.total_matches },
    { icon: Car, label: "Vehicles detected", value: result.vehicles_detected },
    { icon: Layers, label: "Vehicle tracks", value: result.vehicle_tracks },
    { icon: Timer, label: "Search time", value: `${result.processing_time_sec.toFixed(3)}s` },
  ];

  return (
    <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
      {items.map(({ icon: Icon, label, value }) => (
        <div key={label} className="card px-3 py-2.5">
          <div className="mb-1 flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-slate-500">
            <Icon className="h-3.5 w-3.5 text-accent-400" />
            {label}
          </div>
          <p className="text-base font-bold text-white">{value}</p>
        </div>
      ))}
    </div>
  );
}
