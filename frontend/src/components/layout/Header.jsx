import { Link, useLocation } from "react-router-dom";
import { ScanSearch, Car } from "lucide-react";

export default function Header() {
  const location = useLocation();

  return (
    <header className="sticky top-0 z-30 border-b border-ink-700/60 bg-ink-950/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-accent-600 shadow-glow">
            <Car className="h-5 w-5 text-white" strokeWidth={2.25} />
          </span>
          <div className="leading-tight">
            <p className="text-sm font-bold tracking-tight text-white">Vehicle Retrieval</p>
            <p className="text-[11px] font-medium text-slate-500">Attribute-based video search</p>
          </div>
        </Link>

        <div className="flex items-center gap-2 text-xs font-medium text-slate-400">
          <ScanSearch className="h-4 w-4 text-accent-400" />
          <span>{location.pathname === "/" ? "Upload & Index" : "Search & Review"}</span>
        </div>
      </div>
    </header>
  );
}
