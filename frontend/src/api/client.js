import axios from "axios";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_BASE_URL,
});

// Surface a clean, human-readable error message from FastAPI's
// `{"detail": "..."}` error responses everywhere the client is used.
client.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error?.response?.data?.detail;
    error.friendlyMessage = detail || error.message || "Something went wrong.";
    return Promise.reject(error);
  }
);

export default client;
