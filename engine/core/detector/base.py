"""
Detector interface.

Any object detector (YOLOv8, YOLO-World, a future open-vocabulary model,
etc.) can be plugged into the pipeline as long as it implements this
interface. The rest of the system only ever talks to `VehicleDetector`,
never to a concrete implementation.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

import numpy as np

from core.models.data_classes import Detection


class VehicleDetector(ABC):
    """Abstract base class for all vehicle detectors."""

    @abstractmethod
    def detect(self, frame: np.ndarray, frame_idx: int, timestamp: float) -> List[Detection]:
        """
        Run detection on a single BGR frame.

        Args:
            frame: HxWx3 BGR image (as read by OpenCV).
            frame_idx: 0-based index of this frame in the video.
            timestamp: presentation timestamp of this frame, in seconds.

        Returns:
            A list of `Detection` objects, one per detected vehicle above the
            configured confidence threshold. `track_id` is left unset; it is
            populated later by the tracker.
        """
        raise NotImplementedError

    def warmup(self) -> None:
        """Optional hook for implementations that benefit from a warm-up
        inference call (e.g. to trigger lazy CUDA kernel compilation)."""
        return None
