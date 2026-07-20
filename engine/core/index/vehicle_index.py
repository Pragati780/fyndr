"""
`VehicleIndex`: the artifact produced once by indexing a video, and reused
by every subsequent query.

Indexing (detection + tracking + attribute extraction + temporal
aggregation) is the expensive part of this system. Once it has run, the
index captures everything a query needs — per-track vehicle class, color,
confidence and occurrence intervals — so that answering a new query is pure,
cheap, structured filtering with zero video re-processing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from core.models.data_classes import TrackRecord


@dataclass
class IndexingStats:
    """Whole-video statistics captured once at indexing time."""
    total_detections: int
    total_tracks: int
    total_occurrences: int
    indexing_time_sec: float


@dataclass
class VehicleIndex:
    """Full cached index for one video."""
    video_path: str
    fps: float
    frame_count: int
    duration_sec: float
    tracks: Dict[int, TrackRecord] = field(default_factory=dict)
    stats: IndexingStats = None

    def all_tracks(self) -> List[TrackRecord]:
        return list(self.tracks.values())
