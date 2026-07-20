"""
Video I/O helpers.

All frame access goes through `VideoStream`, a thin wrapper around
`cv2.VideoCapture` that yields frames one at a time (streaming — the whole
video is never loaded into memory at once) along with the frame index and
timestamp, which every downstream component keys off of.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Optional, Tuple

import cv2
import numpy as np

from core.models.data_classes import BoundingBox


@dataclass
class VideoInfo:
    fps: float
    frame_count: int
    width: int
    height: int

    @property
    def duration_sec(self) -> float:
        if self.fps <= 0:
            return 0.0
        return self.frame_count / self.fps


class VideoStream:
    """Streaming frame reader for a video file."""

    def __init__(self, video_path: str) -> None:
        self._video_path = video_path
        self._capture = cv2.VideoCapture(video_path)
        if not self._capture.isOpened():
            raise IOError(f"Could not open video file: {video_path}")

        fps = self._capture.get(cv2.CAP_PROP_FPS) or 0.0
        frame_count = int(self._capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(self._capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(self._capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        self.info = VideoInfo(fps=fps, frame_count=frame_count, width=width, height=height)

    def frames(self) -> Iterator[Tuple[int, float, np.ndarray]]:
        """Yield (frame_idx, timestamp_sec, frame) for every frame in order."""
        frame_idx = 0
        fps = self.info.fps or 30.0  # sane fallback if metadata is missing
        while True:
            ok, frame = self._capture.read()
            if not ok:
                break
            timestamp = frame_idx / fps
            yield frame_idx, timestamp, frame
            frame_idx += 1

    def release(self) -> None:
        self._capture.release()

    def __enter__(self) -> "VideoStream":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.release()


def safe_crop(frame: np.ndarray, bbox: BoundingBox) -> Optional[np.ndarray]:
    """
    Crop `frame` to `bbox`, clipping to valid frame bounds. Returns None if
    the resulting crop would be empty.
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = bbox.as_int_tuple()
    x1, x2 = max(0, min(x1, w)), max(0, min(x2, w))
    y1, y2 = max(0, min(y1, h)), max(0, min(y2, h))

    if x2 <= x1 or y2 <= y1:
        return None
    return frame[y1:y2, x1:x2]
