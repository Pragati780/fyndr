import { forwardRef, useImperativeHandle, useRef } from "react";

/**
 * Thin wrapper around the native HTML5 <video> element that exposes an
 * imperative `seekTo(seconds, { autoplay })` method via ref, so the results
 * list can jump the player to an occurrence's start time without lifting
 * playback state into React (the browser already owns that state).
 */
const VideoPlayer = forwardRef(function VideoPlayer({ src }, ref) {
  const videoRef = useRef(null);

  useImperativeHandle(ref, () => ({
    seekTo(seconds, { autoplay = true } = {}) {
      const video = videoRef.current;
      if (!video) return;
      video.currentTime = seconds;
      if (autoplay) {
        video.play().catch(() => {
          /* autoplay can be blocked by the browser; user can press play manually */
        });
      }
    },
  }));

  return (
    <div className="overflow-hidden rounded-2xl border border-ink-700 bg-black shadow-glow">
      <video
        ref={videoRef}
        src={src}
        controls
        className="aspect-video w-full bg-black"
        preload="metadata"
      />
    </div>
  );
});

export default VideoPlayer;
