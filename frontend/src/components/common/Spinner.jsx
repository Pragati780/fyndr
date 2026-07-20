import { Loader2 } from "lucide-react";

export default function Spinner({ label, className = "" }) {
  return (
    <div className={`flex items-center gap-2 text-slate-400 ${className}`}>
      <Loader2 className="h-4 w-4 animate-spin text-accent-400" />
      {label && <span className="text-sm">{label}</span>}
    </div>
  );
}
