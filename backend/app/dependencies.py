"""
Dependency wiring.

Centralizes construction of everything routers/services need:

* Repositories — swap `JsonVideoRepository`/`JsonSearchRepository` for a
  real-database-backed implementation here and nothing else in the app
  needs to change.
* Engine components — the YOLOv8 detector in particular is expensive to
  construct (loads model weights), so it is built once and reused across
  requests rather than per-request.

All providers are wrapped in `functools.lru_cache` so FastAPI's `Depends()`
resolves to the same singleton instance every time.
"""
from __future__ import annotations

from functools import lru_cache

from app.repositories.base import SearchRepository, VideoRepository
from app.repositories.json_store import JsonSearchRepository, JsonVideoRepository
from app.settings import settings
from engine.core.attributes.color_extractor import HSVColorExtractor
from engine.core.detector.yolov8_detector import YOLOv8Detector
from engine.core.matching.matcher import StructuredMatcher
from engine.core.query.parser import QueryParser
from engine.core.tracker.bytetrack_tracker import ByteTrackTracker


@lru_cache
def get_video_repository() -> VideoRepository:
    return JsonVideoRepository(settings.db_dir / "videos.json")


@lru_cache
def get_search_repository() -> SearchRepository:
    return JsonSearchRepository(settings.db_dir / "searches.json")


@lru_cache
def get_detector() -> YOLOv8Detector:
    """
    A single YOLOv8 detector instance, reused across every indexing request.

    Constructing this loads model weights onto the GPU/CPU, so it must not
    happen per-request.
    """
    return YOLOv8Detector()


@lru_cache
def get_color_extractor() -> HSVColorExtractor:
    return HSVColorExtractor()


@lru_cache
def get_query_parser() -> QueryParser:
    return QueryParser()


@lru_cache
def get_matcher() -> StructuredMatcher:
    return StructuredMatcher()


def new_tracker() -> ByteTrackTracker:
    """
    Unlike the detector, a tracker holds per-video temporal state (active
    tracks, Kalman filters) and MUST be a fresh instance per video — never
    cached/shared across indexing jobs.
    """
    return ByteTrackTracker()
