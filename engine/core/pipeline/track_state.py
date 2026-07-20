"""
Per-track state.

For every tracked vehicle, `TrackState` is responsible for two things that
must persist across frames for that track alone:

1. **Color caching** — color extraction is comparatively expensive and
   redundant to run on every single frame once a confident estimate exists.
   `TrackState` decides, per frame, whether the color extractor should be
   re-invoked at all (see `should_recompute_color`), and maintains a
   confidence-weighted running estimate across however many times it *was*
   invoked.
2. **Temporal aggregation** — feeding this track's frame observations into a
   `TemporalAggregator` so that continuous appearances collapse into single
   occurrences instead of one-per-frame noise.

Keeping this logic per-track (rather than global) means it works correctly
in a single streaming pass over the video with O(active tracks) memory,
regardless of video length.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List, Optional

import numpy as np

import config
from core.aggregation.temporal_aggregator import FrameObservation, TemporalAggregator
from core.attributes.base import ColorExtractor
from core.models.data_classes import ColorEstimate, Occurrence


class TrackState:
    """Mutable, per-track accumulator used only during indexing."""

    def __init__(
        self,
        track_id: int,
        color_recompute_interval: int = config.COLOR_RECOMPUTE_INTERVAL_FRAMES,
        low_confidence_threshold: float = config.COLOR_LOW_CONFIDENCE_THRESHOLD,
        gap_tolerance_sec: float = config.AggregationConfig().gap_tolerance_sec,
        min_duration_sec: float = config.AggregationConfig().min_duration_sec,
    ) -> None:
        self.track_id = track_id

        self._color_recompute_interval = color_recompute_interval
        self._low_confidence_threshold = low_confidence_threshold

        self._class_votes: Counter = Counter()
        self._color_weight: Dict[str, float] = defaultdict(float)
        self._cached_color: Optional[str] = None
        self._cached_color_confidence: float = 0.0
        self._frames_since_recompute: int = 0

        self._aggregator = TemporalAggregator(
            gap_tolerance_sec=gap_tolerance_sec,
            min_duration_sec=min_duration_sec,
        )
        self.total_detections = 0

    # ------------------------------------------------------------------ #
    # Color caching
    # ------------------------------------------------------------------ #

    def should_recompute_color(self) -> bool:
        """
        Decide whether the (expensive) color extractor should run on this
        frame, or whether the cached estimate is still trustworthy enough
        to reuse.
        """
        if self._cached_color is None:
            return True
        if self._cached_color_confidence < self._low_confidence_threshold:
            return True
        return self._frames_since_recompute >= self._color_recompute_interval

    def observe_color(self, estimate: ColorEstimate) -> None:
        """Fold a freshly computed color estimate into the running cache."""
        self._frames_since_recompute = 0
        # Confidence-weighted voting: a low-confidence estimate should not
        # be able to flip a well-established color.
        self._color_weight[estimate.color] += max(estimate.confidence, 1e-3)

        best_color = max(self._color_weight, key=self._color_weight.get)
        total_weight = sum(self._color_weight.values())
        self._cached_color = best_color
        self._cached_color_confidence = self._color_weight[best_color] / total_weight

    def skip_color_recompute(self) -> None:
        """Called on frames where the cached color estimate was reused."""
        self._frames_since_recompute += 1

    @property
    def cached_color(self) -> str:
        return self._cached_color or "unknown"

    @property
    def cached_color_confidence(self) -> float:
        return self._cached_color_confidence

    # ------------------------------------------------------------------ #
    # Class voting (majority class across a track's lifetime)
    # ------------------------------------------------------------------ #

    def observe_class(self, class_name: str) -> None:
        self._class_votes[class_name] += 1

    @property
    def majority_class(self) -> str:
        if not self._class_votes:
            return "unknown"
        return self._class_votes.most_common(1)[0][0]

    # ------------------------------------------------------------------ #
    # Temporal aggregation
    # ------------------------------------------------------------------ #

    def observe_frame(self, frame_idx: int, timestamp: float, confidence: float,
                       crop: Optional[np.ndarray]) -> None:
        self.total_detections += 1
        self._aggregator.add_observation(
            FrameObservation(frame_idx=frame_idx, timestamp=timestamp,
                              confidence=confidence, crop=crop)
        )

    def finalize_segments(self) -> List[dict]:
        """Close any still-open occurrence and return all raw segments."""
        return self._aggregator.flush()
