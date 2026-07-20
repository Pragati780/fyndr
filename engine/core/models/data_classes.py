"""
Shared data models used across the whole pipeline.

Keeping these in one module avoids circular imports between components that
otherwise wouldn't need to know about each other (detector <-> aggregator,
etc.) and gives every stage of the pipeline a single, typed contract.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


@dataclass(frozen=True)
class BoundingBox:
    """Axis-aligned bounding box in pixel coordinates."""
    x1: float
    y1: float
    x2: float
    y2: float

    @property
    def width(self) -> float:
        return max(0.0, self.x2 - self.x1)

    @property
    def height(self) -> float:
        return max(0.0, self.y2 - self.y1)

    def as_int_tuple(self) -> tuple:
        return int(self.x1), int(self.y1), int(self.x2), int(self.y2)

    def to_dict(self) -> Dict[str, float]:
        return {"x1": self.x1, "y1": self.y1, "x2": self.x2, "y2": self.y2}


@dataclass
class Detection:
    """A single detector output for one frame, before tracking."""
    frame_idx: int
    timestamp: float          # seconds
    bbox: BoundingBox
    class_name: str           # canonical vehicle class, e.g. "car"
    confidence: float
    track_id: Optional[int] = None  # populated after tracking


@dataclass
class ColorEstimate:
    """Output of an attribute extractor's color estimation."""
    color: str
    confidence: float
    #: full score distribution over all candidate colors (for debugging/UI)
    distribution: Dict[str, float] = field(default_factory=dict)


@dataclass
class Occurrence:
    """
    One continuous appearance interval of a tracked vehicle in the video.

    This is the atomic unit returned to the user: a single track that stayed
    (approximately) continuously visible from `start_time` to `end_time`.
    """
    track_id: int
    vehicle_class: str
    color: str
    color_confidence: float
    start_time: float
    end_time: float
    representative_frame_path: Optional[str]
    representative_confidence: float
    detection_count: int

    @property
    def duration(self) -> float:
        return max(0.0, self.end_time - self.start_time)


@dataclass
class ParsedQuery:
    """Structured representation of a natural-language query."""
    raw_query: str
    vehicle_type: Optional[str] = None
    color: Optional[str] = None

    def is_valid(self) -> bool:
        """A query must specify at least a vehicle type to be actionable."""
        return self.vehicle_type is not None


@dataclass
class TrackRecord:
    """
    Everything the index knows about a single track, computed once at
    indexing time and reused for every future query.
    """
    track_id: int
    vehicle_class: str
    color: str
    color_confidence: float
    occurrences: List[Occurrence] = field(default_factory=list)


@dataclass
class RetrievalStats:
    """Summary counters reported alongside retrieval results."""
    vehicles_detected: int
    vehicle_tracks: int
    occurrences_found: int
    processing_time_sec: float
