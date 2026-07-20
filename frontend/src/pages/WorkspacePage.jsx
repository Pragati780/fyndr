import { useRef, useState } from "react";
import { useParams } from "react-router-dom";
import VideoPlayer from "../components/player/VideoPlayer.jsx";
import SearchBar from "../components/search/SearchBar.jsx";
import SummaryBar from "../components/results/SummaryBar.jsx";
import OccurrenceList from "../components/results/OccurrenceList.jsx";
import Alert from "../components/common/Alert.jsx";
import Spinner from "../components/common/Spinner.jsx";
import { searchVideo, videoStreamUrl } from "../api/videos.js";
import { timestampToSeconds } from "../utils/time.js";

export default function WorkspacePage() {
  const { videoId } = useParams();
  const playerRef = useRef(null);

  const [result, setResult] = useState(null);
  const [activeOccurrenceId, setActiveOccurrenceId] = useState(null);
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async (query) => {
    setError(null);
    setIsSearching(true);
    setActiveOccurrenceId(null);
    try {
      const searchResult = await searchVideo(videoId, query);
      setResult(searchResult);
    } catch (err) {
      setResult(null);
      setError(err.friendlyMessage || "Search failed.");
    } finally {
      setIsSearching(false);
    }
  };

  const handleJumpTo = (occurrence) => {
    setActiveOccurrenceId(occurrence.occurrence_id);
    playerRef.current?.seekTo(timestampToSeconds(occurrence.start_time_sec ?? occurrence.start_time));
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[1.15fr_0.85fr]">
      {/* Left column: video player + search */}
      <div className="space-y-4">
        <VideoPlayer ref={playerRef} src={videoStreamUrl(videoId)} />
        <SearchBar onSearch={handleSearch} isSearching={isSearching} />
        <Alert message={error} onDismiss={() => setError(null)} />
      </div>

      {/* Right column: results */}
      <div className="space-y-4">
        <div>
          <h2 className="mb-2 text-sm font-bold uppercase tracking-wide text-slate-400">
            {result ? `Results for "${result.query}"` : "Search results"}
          </h2>
          {isSearching && <Spinner label="Matching structured attributes against the indexed video…" />}
        </div>

        {result && !isSearching && (
          <>
            <SummaryBar result={result} />
            <OccurrenceList
              occurrences={result.results}
              activeOccurrenceId={activeOccurrenceId}
              onJumpTo={handleJumpTo}
            />
          </>
        )}

        {!result && !isSearching && (
          <div className="card p-8 text-center text-sm text-slate-500">
            Run a search above — e.g. <span className="text-accent-400">"blue truck"</span> — to see
            matched occurrences here.
          </div>
        )}
      </div>
    </div>
  );
}
