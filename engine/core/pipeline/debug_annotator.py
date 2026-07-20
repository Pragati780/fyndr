"""
Debug visualization.

When debug mode is enabled, the indexer saves one annotated frame per frame
that contained a detection, showing the bounding box, track ID, predicted
color and confidence — enough to diagnose retrieval errors (wrong color,
identity switches, missed detections) without re-running the whole pipeline.
"""
from __future__ import annotations

from typing import List, Tuple

import cv2
import numpy as np

from core.models.data_classes import Detection


def draw_debug_frame(
    frame: np.ndarray,
    annotations: List[Tuple[Detection, str, float]],
) -> np.ndarray:
    """
    Args:
        frame: original BGR frame (not mutated; a copy is drawn on and returned).
        annotations: list of (detection, cached_color, cached_color_confidence).

    Returns:
        A copy of `frame` with bounding boxes and labels drawn on it.
    """
    annotated = frame.copy()
    box_color = (0, 220, 0)

    for detection, color_name, color_confidence in annotations:
        x1, y1, x2, y2 = detection.bbox.as_int_tuple()
        cv2.rectangle(annotated, (x1, y1), (x2, y2), box_color, 2)

        label = (
            f"ID {detection.track_id} | {detection.class_name} | "
            f"{color_name} ({color_confidence:.2f}) | det={detection.confidence:.2f}"
        )
        text_y = max(0, y1 - 8)
        (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        cv2.rectangle(annotated, (x1, text_y - text_h - 4), (x1 + text_w + 4, text_y + 2),
                      box_color, -1)
        cv2.putText(annotated, label, (x1 + 2, text_y - 2), cv2.FONT_HERSHEY_SIMPLEX,
                    0.45, (0, 0, 0), 1, cv2.LINE_AA)

    return annotated
