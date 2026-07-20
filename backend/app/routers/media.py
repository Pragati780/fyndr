"""Media serving endpoints: uploaded videos and representative crop images."""
from __future__ import annotations

import mimetypes
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse
from starlette.responses import Response

from app.dependencies import get_video_repository
from app.exceptions import CropNotFoundError, VideoNotFoundError
from app.repositories.base import VideoRepository
from app.settings import settings
from app.utils.range_response import range_file_response

router = APIRouter(tags=["media"])


@router.get("/video/{video_id}")
def get_video(
    video_id: str,
    request: Request,
    video_repository: VideoRepository = Depends(get_video_repository),
) -> Response:
    """Stream an uploaded video, supporting HTTP Range requests for seeking."""
    record = video_repository.get(video_id)
    if record is None:
        raise VideoNotFoundError(video_id)

    file_path = Path(record.stored_path)
    if not file_path.exists():
        raise VideoNotFoundError(video_id)

    media_type = mimetypes.guess_type(str(file_path))[0] or "video/mp4"
    return range_file_response(request, file_path, media_type)


@router.get("/crops/{filepath:path}")
def get_crop(filepath: str) -> FileResponse:
    """
    Serve a representative occurrence crop.

    `filepath` is `<video_id>/<filename>.jpg`, matching the URLs returned in
    `representative_frame` by the search endpoint.
    """
    full_path = (settings.crops_dir / filepath).resolve()
    crops_root = settings.crops_dir.resolve()

    # Guard against path traversal outside the crops directory.
    if crops_root not in full_path.parents and full_path != crops_root:
        raise CropNotFoundError(filepath)

    if not full_path.exists() or not full_path.is_file():
        raise CropNotFoundError(filepath)

    return FileResponse(full_path, media_type="image/jpeg")
