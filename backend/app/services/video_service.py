"""Business logic for uploading and registering videos."""
from __future__ import annotations

import logging
import shutil
from pathlib import Path

from fastapi import UploadFile

from app.exceptions import InvalidVideoFileError
from app.repositories.base import VideoRepository
from app.schemas.video import VideoRecord
from app.settings import settings
from app.utils.ids import new_id
from engine.utils.video_utils import VideoStream

logger = logging.getLogger(__name__)


class VideoService:
    def __init__(self, video_repository: VideoRepository) -> None:
        self._repo = video_repository

    def save_upload(self, upload: UploadFile) -> VideoRecord:
        extension = Path(upload.filename or "").suffix.lower()
        if extension not in settings.allowed_video_extensions:
            raise InvalidVideoFileError(
                f"Unsupported file extension '{extension}'. "
                f"Allowed: {', '.join(settings.allowed_video_extensions)}"
            )

        video_id = new_id("vid")
        stored_path = settings.uploads_dir / f"{video_id}{extension}"

        with stored_path.open("wb") as out_file:
            shutil.copyfileobj(upload.file, out_file)

        size_bytes = stored_path.stat().st_size
        fps, duration_sec = self._probe(stored_path)

        record = VideoRecord(
            video_id=video_id,
            filename=upload.filename or stored_path.name,
            stored_path=str(stored_path),
            status="uploaded",
            size_bytes=size_bytes,
            duration_sec=duration_sec,
            fps=fps,
        )
        self._repo.create(record)
        logger.info("Video %s uploaded (%s, %.1f MB, %.1fs)",
                     video_id, upload.filename, size_bytes / (1024 * 1024), duration_sec or 0.0)
        return record

    @staticmethod
    def _probe(video_path: Path):
        """Read basic video metadata (fps, duration) without fully decoding it."""
        try:
            with VideoStream(str(video_path)) as stream:
                return stream.info.fps, stream.info.duration_sec
        except Exception:
            logger.warning("Could not probe metadata for %s", video_path, exc_info=True)
            return None, None
