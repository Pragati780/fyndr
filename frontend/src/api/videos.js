import client, { API_BASE_URL } from "./client.js";

/** Upload a video file, reporting progress via `onProgress(percent)`. */
export async function uploadVideo(file, onProgress) {
  const formData = new FormData();
  formData.append("file", file);

  const { data } = await client.post("/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress: (event) => {
      if (!onProgress || !event.total) return;
      onProgress(Math.round((event.loaded / event.total) * 100));
    },
  });
  return data;
}

/** Run indexing (detection + tracking + attribute extraction) on a video. */
export async function indexVideo(videoId, options = {}) {
  const { data } = await client.post("/index", {
    video_id: videoId,
    debug: options.debug ?? false,
  });
  return data;
}

/** Run a natural-language search query against an indexed video. */
export async function searchVideo(videoId, query) {
  const { data } = await client.post("/search", { video_id: videoId, query });
  return data;
}

/** Fetch a previously run search's results by its search_id. */
export async function getSearchResults(searchId) {
  const { data } = await client.get(`/results/${searchId}`);
  return data;
}

/** Build the absolute streaming URL for an uploaded video. */
export function videoStreamUrl(videoId) {
  return `${API_BASE_URL}/video/${videoId}`;
}

/** Build the absolute URL for a representative crop returned by /search. */
export function cropUrl(representativeFramePath) {
  if (!representativeFramePath) return null;
  return `${API_BASE_URL}${representativeFramePath}`;
}
