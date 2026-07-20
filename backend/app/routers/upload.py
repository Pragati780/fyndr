"""Video upload endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends, UploadFile, File

from app.dependencies import get_video_repository
from app.repositories.base import VideoRepository
from app.schemas.video import VideoUploadResponse
from app.services.video_service import VideoService

router = APIRouter(tags=["upload"])


@router.post("/upload", response_model=VideoUploadResponse, status_code=201)
def upload_video(
    file: UploadFile = File(..., description="Video file (.mp4, .mov, .avi, .mkv, .webm)"),
    video_repository: VideoRepository = Depends(get_video_repository),
) -> VideoUploadResponse:
    """Upload a video and register it for later indexing."""
    service = VideoService(video_repository)
    record = service.save_upload(file)
    return VideoUploadResponse(
        video_id=record.video_id,
        filename=record.filename,
        status=record.status,
        duration_sec=record.duration_sec,
        size_bytes=record.size_bytes,
    )
