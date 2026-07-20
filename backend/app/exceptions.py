"""
Domain-specific exceptions for the backend.

Raised by services and repositories, caught centrally in `app/main.py` via
FastAPI exception handlers, and translated into consistent JSON error
responses (`{"detail": "..."}`) with the appropriate HTTP status code.
"""
from __future__ import annotations


class AppError(Exception):
    """Base class for all handled application errors."""
    status_code: int = 500

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class VideoNotFoundError(AppError):
    status_code = 404

    def __init__(self, video_id: str) -> None:
        super().__init__(f"No video found with id '{video_id}'.")


class InvalidVideoFileError(AppError):
    status_code = 400


class VideoNotIndexedError(AppError):
    status_code = 409

    def __init__(self, video_id: str) -> None:
        super().__init__(
            f"Video '{video_id}' has not been indexed yet. Call POST /index first."
        )


class IndexingInProgressError(AppError):
    status_code = 409

    def __init__(self, video_id: str) -> None:
        super().__init__(f"Video '{video_id}' is already being indexed.")


class SearchNotFoundError(AppError):
    status_code = 404

    def __init__(self, search_id: str) -> None:
        super().__init__(f"No search result found with id '{search_id}'.")


class InvalidQueryError(AppError):
    status_code = 400


class CropNotFoundError(AppError):
    status_code = 404

    def __init__(self, filename: str) -> None:
        super().__init__(f"No representative crop found for '{filename}'.")
