import { useState } from "react";
import { Search } from "lucide-react";

const EXAMPLE_QUERIES = ["white car", "blue truck", "red car", "black bus", "yellow motorcycle"];

export default function SearchBar({ onSearch, isSearching }) {
  const [query, setQuery] = useState("");

  const submit = (event) => {
    event.preventDefault();
    if (!query.trim() || isSearching) return;
    onSearch(query.trim());
  };

  return (
    <form onSubmit={submit} className="card p-4">
      <div className="flex gap-2">
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder='Search by vehicle attribute, e.g. "blue truck"'
            className="input-field pl-10"
          />
        </div>
        <button type="submit" className="btn-primary shrink-0" disabled={isSearching || !query.trim()}>
          {isSearching ? "Searching…" : "Search"}
        </button>
      </div>

      <div className="mt-3 flex flex-wrap gap-1.5">
        {EXAMPLE_QUERIES.map((example) => (
          <button
            key={example}
            type="button"
            onClick={() => {
              setQuery(example);
              onSearch(example);
            }}
            className="badge transition-colors hover:border-accent-600 hover:text-accent-300"
          >
            {example}
          </button>
        ))}
      </div>
    </form>
  );
}
