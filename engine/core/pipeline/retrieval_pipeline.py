"""
`RetrievalPipeline`: answers a natural-language query against an already
built `VehicleIndex`.

This is the "cheap" half of the system — no video decoding, no detection,
no tracking, no color extraction. Just: parse the query, filter the cached
track records with the structured matcher, and flatten the matching
occurrences into a time-ordered result.
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import List

from core.index.vehicle_index import VehicleIndex
from core.matching.matcher import StructuredMatcher
from core.models.data_classes import Occurrence, ParsedQuery, RetrievalStats
from core.query.parser import QueryParser

logger = logging.getLogger(__name__)


@dataclass
class RetrievalResult:
    """Everything needed to render a retrieval report for one query."""
    query: ParsedQuery
    occurrences: List[Occurrence] = field(default_factory=list)
    stats: RetrievalStats = None


class RetrievalPipeline:
    """Parses a query and matches it against a cached `VehicleIndex`."""

    def __init__(self, parser: QueryParser = None, matcher: StructuredMatcher = None) -> None:
        self._parser = parser or QueryParser()
        self._matcher = matcher or StructuredMatcher()

    def retrieve(self, index: VehicleIndex, raw_query: str) -> RetrievalResult:
        start_time = time.time()

        parsed_query = self._parser.parse(raw_query)
        if not parsed_query.is_valid():
            logger.warning(
                "Could not identify a vehicle type in query %r; no results will be returned.",
                raw_query,
            )
            elapsed = time.time() - start_time
            return RetrievalResult(
                query=parsed_query,
                occurrences=[],
                stats=self._build_stats(index, 0, elapsed),
            )

        matching_tracks = self._matcher.find_matching_tracks(index.all_tracks(), parsed_query)

        occurrences: List[Occurrence] = []
        for track in matching_tracks:
            occurrences.extend(track.occurrences)
        occurrences.sort(key=lambda occ: occ.start_time)

        elapsed = time.time() - start_time
        stats = self._build_stats(index, len(occurrences), elapsed)

        return RetrievalResult(query=parsed_query, occurrences=occurrences, stats=stats)

    @staticmethod
    def _build_stats(index: VehicleIndex, occurrences_found: int, elapsed: float) -> RetrievalStats:
        total_detections = index.stats.total_detections if index.stats else 0
        total_tracks = index.stats.total_tracks if index.stats else len(index.tracks)
        return RetrievalStats(
            vehicles_detected=total_detections,
            vehicle_tracks=total_tracks,
            occurrences_found=occurrences_found,
            processing_time_sec=elapsed,
        )
