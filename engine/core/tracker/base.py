"""
Tracker interface.

Tracking is kept strictly independent from retrieval: a tracker's only job
is to assign stable IDs to detections across frames. It knows nothing about
colors, queries, or occurrences.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

import numpy as np

from core.models.data_classes import Detection


class VehicleTracker(ABC):
    """Abstract base class for all multi-object trackers."""

    @abstractmethod
    def update(self, detections: List[Detection], frame: np.ndarray) -> List[Detection]:
        """
        Associate a new frame's detections with existing tracks.

        Args:
            detections: detections produced by the detector for this frame
                (with `track_id` unset).
            frame: the raw frame, in case the tracker needs appearance
                features (not required by ByteTrack, but kept in the
                interface for trackers that do use appearance, e.g. DeepSORT).

        Returns:
            The same detections, each with `track_id` populated. Detections
            that could not be associated with a track and did not spawn a
            new one (e.g. below the tracker's own activation threshold) may
            be dropped.
        """
        raise NotImplementedError

    def reset(self) -> None:
        """Optional hook to clear internal state between videos."""
        return None
