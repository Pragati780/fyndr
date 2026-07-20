/** Parse a "MM:SS.ss" timestamp (as returned by the backend) into seconds. */
export function timestampToSeconds(timestamp) {
  if (typeof timestamp === "number") return timestamp;
  const [minutes, seconds] = timestamp.split(":");
  return parseInt(minutes, 10) * 60 + parseFloat(seconds);
}

/** Format a raw seconds value the same way the backend does, "MM:SS.ss". */
export function secondsToTimestamp(totalSeconds) {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds - minutes * 60;
  return `${String(minutes).padStart(2, "0")}:${seconds.toFixed(2).padStart(5, "0")}`;
}
