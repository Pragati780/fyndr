import { useCallback, useRef, useState } from "react";
import { UploadCloud, FileVideo } from "lucide-react";

/**
 * Drag-and-drop / click-to-browse video file picker.
 * Purely presentational — the parent owns upload state and progress.
 */
export default function UploadDropzone({ onFileSelected, selectedFile, disabled }) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleDrop = useCallback(
    (event) => {
      event.preventDefault();
      setIsDragging(false);
      if (disabled) return;
      const file = event.dataTransfer.files?.[0];
      if (file) onFileSelected(file);
    },
    [onFileSelected, disabled]
  );

  return (
    <div
      onDragOver={(event) => {
        event.preventDefault();
        if (!disabled) setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      onClick={() => !disabled && inputRef.current?.click()}
      className={`group flex cursor-pointer flex-col items-center justify-center gap-3 rounded-2xl border-2
        border-dashed px-6 py-14 text-center transition-colors
        ${isDragging ? "border-accent-500 bg-accent-950/40" : "border-ink-600 bg-ink-900/40 hover:border-accent-700"}
        ${disabled ? "cursor-not-allowed opacity-50" : ""}`}
    >
      <input
        ref={inputRef}
        type="file"
        accept="video/mp4,video/quicktime,video/x-msvideo,video/x-matroska,video/webm"
        className="hidden"
        disabled={disabled}
        onChange={(event) => {
          const file = event.target.files?.[0];
          if (file) onFileSelected(file);
        }}
      />

      {selectedFile ? (
        <>
          <FileVideo className="h-10 w-10 text-accent-400" />
          <div>
            <p className="text-sm font-semibold text-white">{selectedFile.name}</p>
            <p className="text-xs text-slate-500">
              {(selectedFile.size / (1024 * 1024)).toFixed(1)} MB — click to choose a different file
            </p>
          </div>
        </>
      ) : (
        <>
          <UploadCloud className="h-10 w-10 text-slate-500 transition-colors group-hover:text-accent-400" />
          <div>
            <p className="text-sm font-semibold text-white">Drag & drop a video, or click to browse</p>
            <p className="text-xs text-slate-500">MP4, MOV, AVI, MKV or WebM</p>
          </div>
        </>
      )}
    </div>
  );
}
