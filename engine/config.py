"""
Central configuration for the Vehicle Attribute Retrieval System.

Keeping thresholds, vocabularies and paths in one place makes the system
easy to tune without touching pipeline logic.
"""
from dataclasses import dataclass, field
from typing import Dict, List


# --------------------------------------------------------------------------- #
# Detector configuration
# --------------------------------------------------------------------------- #

#: Maps COCO class names (as produced by a stock YOLOv8 COCO checkpoint) to
#: the canonical vehicle-class vocabulary used throughout the rest of the
#: system. Extend this mapping to add new vehicle classes.
VEHICLE_CLASS_MAP: Dict[str, str] = {
    "car": "car",
    "truck": "truck",
    "bus": "bus",
    "motorcycle": "motorcycle",
    "bicycle": "bicycle",
}

#: Minimum detector confidence for a box to be considered at all.
DETECTOR_CONFIDENCE_THRESHOLD: float = 0.35

#: YOLOv8 checkpoint. "yolov8n.pt" is the smallest/fastest COCO checkpoint
#: and is downloaded automatically by ultralytics on first use.
YOLOV8_WEIGHTS: str = "yolov8n.pt"

#: Batch size used when the detector supports batched inference.
DETECTOR_BATCH_SIZE: int = 1


# --------------------------------------------------------------------------- #
# Tracker configuration
# --------------------------------------------------------------------------- #

@dataclass
class TrackerConfig:
    track_activation_threshold: float = 0.25
    lost_track_buffer: int = 30        # frames a track may be "lost" before dropped
    minimum_matching_threshold: float = 0.8
    frame_rate: int = 30                # overwritten with the real video FPS at runtime


# --------------------------------------------------------------------------- #
# Color extraction configuration
# --------------------------------------------------------------------------- #

#: Named colors supported by the HSV extractor, expressed as (H_range, S_range, V_range)
#: in OpenCV's HSV convention (H: 0-179, S: 0-255, V: 0-255). A color may map to
#: multiple disjoint hue ranges (e.g. red wraps around 0/179).
COLOR_HSV_RANGES: Dict[str, List[Dict[str, tuple]]] = {
    "red":    [{"h": (0, 8),    "s": (70, 255), "v": (60, 255)},
               {"h": (172, 179), "s": (70, 255), "v": (60, 255)}],
    "orange": [{"h": (9, 20),   "s": (70, 255), "v": (60, 255)}],
    "yellow": [{"h": (21, 33),  "s": (60, 255), "v": (60, 255)}],
    "green":  [{"h": (34, 85),  "s": (50, 255), "v": (40, 255)}],
    "blue":   [{"h": (86, 128), "s": (50, 255), "v": (40, 255)}],
    "brown":  [{"h": (9, 20),   "s": (40, 180), "v": (40, 140)}],
    # Achromatic colors are distinguished by saturation/value, not hue.
    "white":  [{"h": (0, 179), "s": (0, 40),  "v": (180, 255)}],
    "silver": [{"h": (0, 179), "s": (0, 40),  "v": (120, 180)}],
    "gray":   [{"h": (0, 179), "s": (0, 45),  "v": (60, 120)}],
    "black":  [{"h": (0, 179), "s": (0, 255), "v": (0, 55)}],
}

#: Colors that are visually close and therefore prone to confusion. Used to
#: soften confidence when the top-2 candidates fall in the same cluster.
AMBIGUOUS_COLOR_GROUPS: List[List[str]] = [
    ["white", "silver", "gray"],
]

#: Minimum fraction of "confident" pixels required before a color estimate
#: is trusted at all.
COLOR_MIN_PIXEL_FRACTION: float = 0.15

#: Re-run color extraction on a tracked vehicle only every N frames once a
#: confident estimate has been cached (avoids recomputation).
COLOR_RECOMPUTE_INTERVAL_FRAMES: int = 15

#: If the cached color confidence drops below this, re-extract every frame
#: until confidence recovers.
COLOR_LOW_CONFIDENCE_THRESHOLD: float = 0.55


# --------------------------------------------------------------------------- #
# Temporal aggregation configuration
# --------------------------------------------------------------------------- #

@dataclass
class AggregationConfig:
    #: Maximum gap (seconds) between two detections of the same track that
    #: still counts as one continuous occurrence (bridges brief missed
    #: detections / occlusions).
    gap_tolerance_sec: float = 1.0

    #: Minimum occurrence duration (seconds) to be reported. Filters out
    #: spurious single-frame detections.
    min_duration_sec: float = 0.5


# --------------------------------------------------------------------------- #
# Query parser vocabulary
# --------------------------------------------------------------------------- #

VEHICLE_TYPE_SYNONYMS: Dict[str, str] = {
    "car": "car", "sedan": "car", "vehicle": "car", "automobile": "car",
    "truck": "truck", "pickup": "truck", "lorry": "truck",
    "bus": "bus", "coach": "bus",
    "motorcycle": "motorcycle", "motorbike": "motorcycle", "bike": "motorcycle",
    "scooter": "motorcycle",
    "bicycle": "bicycle", "cycle": "bicycle", "pedal bike": "bicycle",
}

COLOR_SYNONYMS: Dict[str, str] = {
    "white": "white",
    "black": "black",
    "gray": "gray", "grey": "gray",
    "silver": "silver",
    "red": "red",
    "blue": "blue",
    "green": "green",
    "yellow": "yellow",
    "orange": "orange",
    "brown": "brown", "tan": "brown",
}


# --------------------------------------------------------------------------- #
# Matching configuration
# --------------------------------------------------------------------------- #

#: Minimum color-match confidence for a track to be accepted for a color-
#: constrained query.
MATCH_COLOR_CONFIDENCE_THRESHOLD: float = 0.45


# --------------------------------------------------------------------------- #
# Output configuration
# --------------------------------------------------------------------------- #

DEFAULT_CROPS_DIR: str = "data/crops"
DEFAULT_DEBUG_DIR: str = "data/debug"
DEFAULT_INDEX_DIR: str = "data/index"
JPEG_QUALITY: int = 92
