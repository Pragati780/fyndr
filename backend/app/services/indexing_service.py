"""
Indexing service.

Thin orchestration layer around `engine.core.pipeline.indexer.VideoIndexer`.
This is the only place in the backend that touches the engine's indexing
pipeline — it does not reimplement or alter any retrieval logic, it simply
wires the engine's own components together per request and persists the
resulting `VehicleIndex`.
"""
from __future__ import annotations

import logging

from app.dependencies import get_color_extractor, get_detector, new_tracker
from app.exceptions import IndexingInProgressError, VideoNotFoundError
from app.repositories.base import VideoRepository
from app.schemas.video import IndexRequest, IndexResponse
from app.settings import settings
from engine.core.index.serializer import save_index
from engine.core.pipeline.indexer import VideoIndexer

logger = logging.getLogger(__name__)


class IndexingService:
    def __init__(self, video_repository: VideoRepository) -> None:
        self._repo = video_repository

    def run_indexing(self, request: IndexRequest) -> IndexResponse:
        record = self._repo.get(request.video_id)
        if record is None:
            raise VideoNotFoundError(request.video_id)
        if record.status == "indexing":
            raise IndexingInProgressError(request.video_id)

        record.status = "indexing"
        self._repo.update(record)

        try:
            indexer = VideoIndexer(
                detector=get_detector(),
                tracker=new_tracker(),
                color_extractor=get_color_extractor(),
                crops_dir=str(settings.crops_dir / request.video_id),
                debug=request.debug,
                debug_dir=str(settings.debug_dir / request.video_id),
                **({"gap_tolerance_sec": request.gap_tolerance_sec}
                   if request.gap_tolerance_sec is not None else {}),
                **({"min_duration_sec": request.min_duration_sec}
                   if request.min_duration_sec is not None else {}),
            )
            vehicle_index = indexer.index(record.stored_path)

            index_path = settings.index_dir / f"{request.video_id}.json"
            save_index(vehicle_index, str(index_path))

            record.status = "indexed"
            record.index_path = str(index_path)
            record.total_detections = vehicle_index.stats.total_detections
            record.total_tracks = vehicle_index.stats.total_tracks
            record.total_occurrences = vehicle_index.stats.total_occurrences
            record.fps = vehicle_index.fps
            record.duration_sec = vehicle_index.duration_sec
            record.error_message = None
            self._repo.update(record)

            return IndexResponse(
                video_id=record.video_id,
                status="indexed",
                total_detections=vehicle_index.stats.total_detections,
                total_tracks=vehicle_index.stats.total_tracks,
                total_occurrences=vehicle_index.stats.total_occurrences,
                processing_time_sec=round(vehicle_index.stats.indexing_time_sec, 3),
            )
        except Exception as exc:
            logger.exception("Indexing failed for video %s", request.video_id)
            record.status = "failed"
            record.error_message = str(exc)
            self._repo.update(record)
            raise
