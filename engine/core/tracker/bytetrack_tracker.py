"""
ByteTrack implementation of the `VehicleTracker` interface.

Wraps the well-tested ByteTrack implementation shipped by the `supervision`
library rather than re-implementing the algorithm from scratch. Only the
adapter logic (Detection <-> supervision.Detections conversion) lives here.
"""
from __future__ import annotations

import logging
from typing import Dict, List

import numpy as np

import config
from core.models.data_classes import BoundingBox, Detection
from core.tracker.base import VehicleTracker

logger = logging.getLogger(__name__)


class ByteTrackTracker(VehicleTracker):
    """Multi-object tracker backed by ByteTrack (via `supervision`)."""

    def __init__(self, tracker_config: config.TrackerConfig = None) -> None:
        self._config = tracker_config or config.TrackerConfig()
        self._tracker = self._build_tracker(self._config)

        # supervision.Detections requires integer class ids; keep a stable
        # bidirectional mapping between our canonical class names and ints.
        self._class_name_to_id: Dict[str, int] = {}
        self._class_id_to_name: Dict[int, str] = {}

    @staticmethod
    def _build_tracker(tracker_config: "config.TrackerConfig"):
        try:
            import supervision as sv
        except ImportError as exc:
            raise ImportError(
                "supervision is required for ByteTrackTracker. "
                "Install it with `pip install supervision`."
            ) from exc

        return sv.ByteTrack(
            track_activation_threshold=tracker_config.track_activation_threshold,
            lost_track_buffer=tracker_config.lost_track_buffer,
            minimum_matching_threshold=tracker_config.minimum_matching_threshold,
            frame_rate=tracker_config.frame_rate,
        )

    def _class_id_for(self, class_name: str) -> int:
        if class_name not in self._class_name_to_id:
            new_id = len(self._class_name_to_id)
            self._class_name_to_id[class_name] = new_id
            self._class_id_to_name[new_id] = class_name
        return self._class_name_to_id[class_name]

    def update(self, detections: List[Detection], frame: np.ndarray) -> List[Detection]:
        import supervision as sv

        if not detections:
            # Still call update with an empty batch so the tracker can age
            # out lost tracks correctly.
            empty = sv.Detections.empty()
            self._tracker.update_with_detections(empty)
            return []

        xyxy = np.array([d.bbox.as_int_tuple() for d in detections], dtype=np.float32)
        confidence = np.array([d.confidence for d in detections], dtype=np.float32)
        class_id = np.array([self._class_id_for(d.class_name) for d in detections], dtype=int)

        sv_detections = sv.Detections(xyxy=xyxy, confidence=confidence, class_id=class_id)
        tracked = self._tracker.update_with_detections(sv_detections)

        results: List[Detection] = []
        for i in range(len(tracked)):
            track_id = tracked.tracker_id[i]
            if track_id is None:
                continue  # not yet confirmed as a stable track

            box = tracked.xyxy[i]
            class_name = self._class_id_to_name[int(tracked.class_id[i])]

            results.append(
                Detection(
                    frame_idx=detections[0].frame_idx,
                    timestamp=detections[0].timestamp,
                    bbox=BoundingBox(*[float(v) for v in box]),
                    class_name=class_name,
                    confidence=float(tracked.confidence[i]),
                    track_id=int(track_id),
                )
            )
        return results

    def reset(self) -> None:
        self._tracker.reset()
