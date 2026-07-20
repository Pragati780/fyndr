"""
Search service.

Thin orchestration layer around
`engine.core.pipeline.retrieval_pipeline.RetrievalPipeline`. Loads the
cached `VehicleIndex` for a video and delegates query parsing + structured
matching entirely to the engine; this module's only job is translating the
engine's `RetrievalResult` into the backend's public JSON contract (and
turning absolute crop file paths into servable API URLs).
"""
from __future__ import annotations

import logging
from pathlib import Path

from app.dependencies import get_matcher, get_query_parser
from app.exceptions import InvalidQueryError, VideoNotIndexedError, VideoNotFoundError
from app.repositories.base import SearchRepository, VideoRepository
from app.schemas.search import OccurrenceAttributes, OccurrenceResult, SearchRequest, SearchResponse
from app.utils.ids import new_id
from engine.core.index.serializer import load_index
from engine.core.pipeline.retrieval_pipeline import RetrievalPipeline
from engine.utils.time_utils import format_duration, format_timestamp

logger = logging.getLogger(__name__)


class SearchService:
    def __init__(self, video_repository: VideoRepository, search_repository: SearchRepository) -> None:
        self._video_repo = video_repository
        self._search_repo = search_repository
        self._pipeline = RetrievalPipeline(parser=get_query_parser(), matcher=get_matcher())

    def search(self, request: SearchRequest) -> SearchResponse:
        video = self._video_repo.get(request.video_id)
        if video is None:
            raise VideoNotFoundError(request.video_id)
        if video.status != "indexed" or not video.index_path:
            raise VideoNotIndexedError(request.video_id)

        vehicle_index = load_index(video.index_path)
        result = self._pipeline.retrieve(vehicle_index, request.query)

        if not result.query.is_valid():
            raise InvalidQueryError(
                f"Could not recognize a supported vehicle type in query '{request.query}'. "
                "Try something like 'blue truck' or 'white car'."
            )

        results = []
        for idx, occ in enumerate(result.occurrences, start=1):
            crop_filename = Path(occ.representative_frame_path).name if occ.representative_frame_path else None
            representative_url = (
                f"/crops/{request.video_id}/{crop_filename}" if crop_filename else None
            )

            results.append(OccurrenceResult(
                occurrence_id=idx,
                track_id=occ.track_id,
                vehicle_class=occ.vehicle_class.capitalize(),
                attributes=OccurrenceAttributes(color=occ.color.capitalize()),
                confidence=round(occ.representative_confidence, 3),
                color_confidence=round(occ.color_confidence, 3),
                start_time=format_timestamp(occ.start_time),
                end_time=format_timestamp(occ.end_time),
                start_time_sec=round(occ.start_time, 2),
                end_time_sec=round(occ.end_time, 2),
                duration=format_duration(occ.duration),
                representative_frame=representative_url,
            ))

        response = SearchResponse(
            search_id=new_id("srch"),
            video_id=request.video_id,
            query=request.query,
            parsed_vehicle_type=result.query.vehicle_type,
            parsed_color=result.query.color,
            total_matches=len(results),
            results=results,
            vehicles_detected=result.stats.vehicles_detected,
            vehicle_tracks=result.stats.vehicle_tracks,
            processing_time_sec=round(result.stats.processing_time_sec, 3),
        )
        self._search_repo.create(response)
        logger.info("Search %s on video %s (%r) -> %d matches",
                     response.search_id, request.video_id, request.query, len(results))
        return response

    def get_previous(self, search_id: str):
        return self._search_repo.get(search_id)
