"""
YOLOv8-based implementation of the `VehicleDetector` interface.

Uses the standard COCO-pretrained checkpoint and restricts detections to the
vehicle classes defined in `config.VEHICLE_CLASS_MAP`. If a different
detector is desired in the future (e.g. YOLO-World for open-vocabulary
classes), implement `VehicleDetector` in a new module — nothing else in the
pipeline needs to change.
"""
from __future__ import annotations

import logging
from typing import List, Optional

import numpy as np

import config
from core.detector.base import VehicleDetector
from core.models.data_classes import BoundingBox, Detection

logger = logging.getLogger(__name__)


class YOLOv8Detector(VehicleDetector):
    """Vehicle detector backed by an Ultralytics YOLOv8 checkpoint."""

    def __init__(
        self,
        weights: str = config.YOLOV8_WEIGHTS,
        confidence_threshold: float = config.DETECTOR_CONFIDENCE_THRESHOLD,
        device: Optional[str] = None,
    ) -> None:
        """
        Args:
            weights: path or name of the YOLOv8 checkpoint.
            confidence_threshold: minimum confidence for a box to be kept.
            device: "cuda", "cpu" or None (auto-select: CUDA if available).
        """
        self._confidence_threshold = confidence_threshold
        self._device = device or self._auto_select_device()
        self._model = self._load_model(weights)

        # Map the model's own class-index -> name table onto our canonical
        # vehicle vocabulary, keeping only classes we care about.
        self._class_id_to_vehicle: dict = {}
        for class_id, class_name in self._model.names.items():
            canonical = config.VEHICLE_CLASS_MAP.get(class_name)
            if canonical is not None:
                self._class_id_to_vehicle[class_id] = canonical

        logger.info(
            "YOLOv8Detector initialised on device=%s with %d vehicle classes",
            self._device, len(self._class_id_to_vehicle),
        )

    @staticmethod
    def _auto_select_device() -> str:
        try:
            import torch
            return "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            return "cpu"

    @staticmethod
    def _load_model(weights: str):
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise ImportError(
                "ultralytics is required for YOLOv8Detector. "
                "Install it with `pip install ultralytics`."
            ) from exc
        return YOLO(weights)

    def warmup(self) -> None:
        dummy = np.zeros((640, 640, 3), dtype=np.uint8)
        self._model.predict(dummy, device=self._device, verbose=False)

    def detect(self, frame: np.ndarray, frame_idx: int, timestamp: float) -> List[Detection]:
        results = self._model.predict(
            frame,
            device=self._device,
            conf=self._confidence_threshold,
            classes=list(self._class_id_to_vehicle.keys()) or None,
            verbose=False,
        )

        detections: List[Detection] = []
        if not results:
            return detections

        boxes = results[0].boxes
        if boxes is None:
            return detections

        for box in boxes:
            class_id = int(box.cls.item())
            canonical_class = self._class_id_to_vehicle.get(class_id)
            if canonical_class is None:
                continue  # not one of our vehicle classes

            confidence = float(box.conf.item())
            x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]

            detections.append(
                Detection(
                    frame_idx=frame_idx,
                    timestamp=timestamp,
                    bbox=BoundingBox(x1, y1, x2, y2),
                    class_name=canonical_class,
                    confidence=confidence,
                )
            )

        return detections
