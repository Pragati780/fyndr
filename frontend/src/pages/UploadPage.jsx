import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, ScanLine } from "lucide-react";
import UploadDropzone from "../components/upload/UploadDropzone.jsx";
import IndexingStatusCard from "../components/upload/IndexingStatusCard.jsx";
import Alert from "../components/common/Alert.jsx";
import { indexVideo, uploadVideo } from "../api/videos.js";

export default function UploadPage() {
  const navigate = useNavigate();

  const [selectedFile, setSelectedFile] = useState(null);
  const [video, setVideo] = useState(null); // upload response: { video_id, filename, ... }
  const [uploadProgress, setUploadProgress] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isIndexing, setIsIndexing] = useState(false);
  const [indexResult, setIndexResult] = useState(null);
  const [error, setError] = useState(null);

  const handleUpload = async () => {
    if (!selectedFile) return;
    setError(null);
    setIsUploading(true);
    setUploadProgress(0);
    try {
      const uploaded = await uploadVideo(selectedFile, setUploadProgress);
      setVideo(uploaded);
    } catch (err) {
      setError(err.friendlyMessage || "Upload failed.");
    } finally {
      setIsUploading(false);
    }
  };

  const handleIndex = async () => {
    if (!video) return;
    setError(null);
    setIsIndexing(true);
    try {
      const result = await indexVideo(video.video_id);
      setIndexResult(result);
    } catch (err) {
      setError(err.friendlyMessage || "Indexing failed.");
    } finally {
      setIsIndexing(false);
    }
  };

  const handleContinue = () => {
    if (video) navigate(`/workspace/${video.video_id}`);
  };

  return (
    <div className="mx-auto max-w-2xl">
      <div className="mb-8 text-center">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-ink-700 bg-ink-900/60 px-3 py-1 text-xs font-medium text-accent-300">
          <ScanLine className="h-3.5 w-3.5" />
          Step 1 of 2 — Upload & Index
        </div>
        <h1 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">
          Upload a video to search it by vehicle attributes
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          The video is indexed once — after that you can run as many natural-language
          searches as you like, instantly.
        </p>
      </div>

      <div className="space-y-4">
        <UploadDropzone
          onFileSelected={(file) => {
            setSelectedFile(file);
            setVideo(null);
            setIndexResult(null);
            setError(null);
          }}
          selectedFile={selectedFile}
          disabled={isUploading || isIndexing}
        />

        <Alert message={error} onDismiss={() => setError(null)} />

        {!video && (
          <button
            className="btn-primary w-full"
            disabled={!selectedFile || isUploading}
            onClick={handleUpload}
          >
            {isUploading ? "Uploading…" : "Upload video"}
          </button>
        )}

        {video && !indexResult && (
          <IndexingStatusCard
            uploadProgress={uploadProgress}
            isIndexing={isIndexing}
            indexResult={indexResult}
          />
        )}

        {video && !indexResult && (
          <button className="btn-primary w-full" disabled={isIndexing} onClick={handleIndex}>
            {isIndexing ? "Indexing…" : "Run indexing"}
          </button>
        )}

        {indexResult && (
          <>
            <IndexingStatusCard
              uploadProgress={uploadProgress}
              isIndexing={isIndexing}
              indexResult={indexResult}
            />
            <button className="btn-primary w-full" onClick={handleContinue}>
              Continue to search
              <ArrowRight className="h-4 w-4" />
            </button>
          </>
        )}
      </div>
    </div>
  );
}
