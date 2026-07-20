"""Pydantic schemas for the search endpoints."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    video_id: str
    query: str = Field(min_length=1, examples=["blue truck", "white car"])


class OccurrenceAttributes(BaseModel):
    color: str


class OccurrenceResult(BaseModel):
    """One matched occurrence, shaped for direct rendering by the frontend."""
    occurrence_id: int
    track_id: int
    vehicle_class: str
    attributes: OccurrenceAttributes
    confidence: float
    color_confidence: float
    start_time: str            # "MM:SS.ss"
    end_time: str               # "MM:SS.ss"
    start_time_sec: float
    end_time_sec: float
    duration: str                # "X.XX sec"
    representative_frame: Optional[str] = None   # API-relative URL, e.g. /crops/<video_id>/<file>


class SearchResponse(BaseModel):
    """Response returned by POST /search and GET /results/{search_id}."""
    search_id: str
    video_id: str
    query: str
    parsed_vehicle_type: Optional[str] = None
    parsed_color: Optional[str] = None
    total_matches: int
    results: List[OccurrenceResult]
    vehicles_detected: int
    vehicle_tracks: int
    processing_time_sec: float
