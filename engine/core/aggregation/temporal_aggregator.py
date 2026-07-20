"""
Temporal aggregation.

Turns a raw, frame-by-frame stream of "this track was seen at time T with
confidence C" observations into a small number of continuous `Occurrence`
intervals — the actual unit of retrieval the user cares about.

A single occurrence should survive brief missed detections (occlusion,
motion blur, a frame the detector missed) without being fragmented into
many spurious sub-intervals. This is controlled by `gap_tolerance_sec`.
Very short, likely-spurious detections are filtered out via
`min_duration_sec`.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import numpy as np

import config
from core.models.data_classes import Occurrence


@dataclass
class FrameObservation:
    """One frame in which a given track was seen."""
    frame_idx: int
    timestamp: float
    confidence: float
    crop: Optional[np.ndarray] = None  # only kept transiently, never persisted whole


class TemporalAggregator:
    """
    Incrementally groups per-frame observations of a single track into
    continuous `Occurrence` intervals.

    Designed to be fed observations in time order via `add_observation`
    (streaming-friendly — no need to buffer the whole video), and finalized
    once at the end via `flush`.
    """

    def __init__(
        self,
        gap_tolerance_sec: float = config.AggregationConfig().gap_tolerance_sec,
        min_duration_sec: float = config.AggregationConfig().min_duration_sec,
    ) -> None:
        self._gap_tolerance_sec = gap_tolerance_sec
        self._min_duration_sec = min_duration_sec

        self._current_start: Optional[float] = None
        self._current_last_time: Optional[float] = None
        self._current_best_conf: float = -1.0
        self._current_best_frame_idx: Optional[int] = None
        self._current_best_timestamp: Optional[float] = None
        self._current_best_crop: Optional[np.ndarray] = None
        self._current_detection_count: int = 0

        self._finished_segments: List[dict] = []

    def add_observation(self, obs: FrameObservation) -> None:
        """Feed one new (time-ordered) observation for this track."""
        if self._current_start is None:
            self._start_new_segment(obs)
            return

        gap = obs.timestamp - self._current_last_time
        if gap > self._gap_tolerance_sec:
            self._close_current_segment()
            self._start_new_segment(obs)
        else:
            self._extend_current_segment(obs)

    def _start_new_segment(self, obs: FrameObservation) -> None:
        self._current_start = obs.timestamp
        self._current_last_time = obs.timestamp
        self._current_best_conf = obs.confidence
        self._current_best_frame_idx = obs.frame_idx
        self._current_best_timestamp = obs.timestamp
        self._current_best_crop = obs.crop
        self._current_detection_count = 1

    def _extend_current_segment(self, obs: FrameObservation) -> None:
        self._current_last_time = obs.timestamp
        self._current_detection_count += 1
        if obs.confidence > self._current_best_conf:
            self._current_best_conf = obs.confidence
            self._current_best_frame_idx = obs.frame_idx
            self._current_best_timestamp = obs.timestamp
            self._current_best_crop = obs.crop

    def _close_current_segment(self) -> None:
        if self._current_start is None:
            return

        duration = self._current_last_time - self._current_start
        if duration >= self._min_duration_sec:
            self._finished_segments.append({
                "start_time": self._current_start,
                "end_time": self._current_last_time,
                "best_confidence": self._current_best_conf,
                "best_frame_idx": self._current_best_frame_idx,
                "best_timestamp": self._current_best_timestamp,
                "best_crop": self._current_best_crop,
                "detection_count": self._current_detection_count,
            })

        self._current_start = None
        self._current_last_time = None
        self._current_best_conf = -1.0
        self._current_best_frame_idx = None
        self._current_best_timestamp = None
        self._current_best_crop = None
        self._current_detection_count = 0

    def flush(self) -> List[dict]:
        """
        Close any still-open segment (the track was visible until the video
        ended) and return every finished segment collected so far.
        """
        self._close_current_segment()
        return self._finished_segments
