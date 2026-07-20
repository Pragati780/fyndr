"""
Structured attribute matching.

Retrieval is driven by explicit attribute equality, not embedding
similarity:

    vehicle_class == query.vehicle_type  AND  color == query.color (if given)

This makes matching decisions fully explainable and debuggable — a track
either satisfies the structured predicate or it doesn't, and the confidence
score is only used as a gate (has the color been estimated reliably enough
to trust it?), never as a soft similarity ranking.
"""
from __future__ import annotations

from typing import List

import config
from core.models.data_classes import ParsedQuery, TrackRecord


class StructuredMatcher:
    """Matches parsed queries against indexed track records."""

    def __init__(self, color_confidence_threshold: float = config.MATCH_COLOR_CONFIDENCE_THRESHOLD) -> None:
        self._color_confidence_threshold = color_confidence_threshold

    def matches(self, track: TrackRecord, query: ParsedQuery) -> bool:
        """Return True if `track` satisfies every attribute in `query`."""
        if not query.is_valid():
            return False

        if track.vehicle_class != query.vehicle_type:
            return False

        if query.color is not None:
            if track.color != query.color:
                return False
            if track.color_confidence < self._color_confidence_threshold:
                # Structured attribute matched, but we don't trust the color
                # estimate enough to call this a confident retrieval hit.
                return False

        return True

    def find_matching_tracks(
        self, tracks: List[TrackRecord], query: ParsedQuery
    ) -> List[TrackRecord]:
        """Filter a list of track records down to those matching the query."""
        return [track for track in tracks if self.matches(track, query)]
