"""Pydantic schemas for video upload and indexing endpoints."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class VideoUploadResponse(BaseModel):
    """Response returned by POST /upload."""
    video_id: str
    filename: str
    status: str = Field(description="uploaded | indexing | indexed | failed")
    duration_sec: Optional[float] = None
    size_bytes: Optional[int] = None


class IndexRequest(BaseModel):
    video_id: str
    debug: bool = Field(default=False, description="Save annotated debug frames.")
    gap_tolerance_sec: Optional[float] = Field(
        default=None, description="Override the engine's default occurrence gap tolerance."
    )
    min_duration_sec: Optional[float] = Field(
        default=None, description="Override the engine's default minimum occurrence duration."
    )


class IndexResponse(BaseModel):
    """Response returned by POST /index."""
    video_id: str
    status: str = Field(description="indexed | failed")
    total_detections: int
    total_tracks: int
    total_occurrences: int
    processing_time_sec: float


class VideoRecord(BaseModel):
    """Internal representation of a video, persisted in the video repository."""
    video_id: str
    filename: str
    stored_path: str
    status: str = "uploaded"          # uploaded | indexing | indexed | failed
    size_bytes: Optional[int] = None
    duration_sec: Optional[float] = None
    fps: Optional[float] = None
    index_path: Optional[str] = None
    total_detections: Optional[int] = None
    total_tracks: Optional[int] = None
    total_occurrences: Optional[int] = None
    error_message: Optional[str] = None
