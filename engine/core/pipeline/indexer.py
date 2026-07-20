"""
`VideoIndexer`: the orchestration layer that runs a video through
detection -> tracking -> attribute extraction -> temporal aggregation
exactly once, producing a `VehicleIndex` that can answer any number of
future queries without touching the video again.

This module intentionally contains no retrieval logic — it doesn't know
what a "query" is. Its only job is to build a complete, structured record of
every vehicle that appeared in the video.
"""
from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Dict, List, Optional

import cv2

import config
from core.attributes.base import ColorExtractor
from core.detector.base import VehicleDetector
from core.index.vehicle_index import IndexingStats, VehicleIndex
from core.models.data_classes import Occurrence, TrackRecord
from core.pipeline.debug_annotator import draw_debug_frame
from core.pipeline.track_state import TrackState
from core.tracker.base import VehicleTracker
from utils.video_utils import VideoStream, safe_crop

logger = logging.getLogger(__name__)


class VideoIndexer:
    """Runs the full indexing pipeline over one video."""

    def __init__(
        self,
        detector: VehicleDetector,
        tracker: VehicleTracker,
        color_extractor: ColorExtractor,
        crops_dir: str = config.DEFAULT_CROPS_DIR,
        debug: bool = False,
        debug_dir: str = config.DEFAULT_DEBUG_DIR,
        gap_tolerance_sec: float = config.AggregationConfig().gap_tolerance_sec,
        min_duration_sec: float = config.AggregationConfig().min_duration_sec,
    ) -> None:
        self._detector = detector
        self._tracker = tracker
        self._color_extractor = color_extractor
        self._crops_dir = Path(crops_dir)
        self._debug = debug
        self._debug_dir = Path(debug_dir)
        self._gap_tolerance_sec = gap_tolerance_sec
        self._min_duration_sec = min_duration_sec

        self._crops_dir.mkdir(parents=True, exist_ok=True)
        if self._debug:
            self._debug_dir.mkdir(parents=True, exist_ok=True)

    def index(self, video_path: str) -> VehicleIndex:
        """Process `video_path` end-to-end and return a complete `VehicleIndex`."""
        logger.info("Starting indexing for %s", video_path)
        start_time = time.time()

        self._tracker.reset()
        self._detector.warmup()

        track_states: Dict[int, TrackState] = {}
        total_detections = 0

        with VideoStream(video_path) as stream:
            video_info = stream.info
            for frame_idx, timestamp, frame in stream.frames():
                detections = self._detector.detect(frame, frame_idx, timestamp)
                tracked = self._tracker.update(detections, frame)

                debug_annotations = []
                for detection in tracked:
                    total_detections += 1
                    state = track_states.setdefault(
                        detection.track_id,
                        TrackState(
                            track_id=detection.track_id,
                            gap_tolerance_sec=self._gap_tolerance_sec,
                            min_duration_sec=self._min_duration_sec,
                        ),
                    )
                    state.observe_class(detection.class_name)

                    crop = safe_crop(frame, detection.bbox)
                    if crop is not None:
                        if state.should_recompute_color():
                            estimate = self._color_extractor.extract(crop)
                            state.observe_color(estimate)
                        else:
                            state.skip_color_recompute()

                    state.observe_frame(
                        frame_idx=frame_idx,
                        timestamp=timestamp,
                        confidence=detection.confidence,
                        crop=crop,
                    )

                    if self._debug:
                        debug_annotations.append(
                            (detection, state.cached_color, state.cached_color_confidence)
                        )

                if self._debug and debug_annotations:
                    self._save_debug_frame(frame, frame_idx, debug_annotations)

        tracks, total_occurrences = self._finalize_tracks(track_states)

        elapsed = time.time() - start_time
        stats = IndexingStats(
            total_detections=total_detections,
            total_tracks=len(tracks),
            total_occurrences=total_occurrences,
            indexing_time_sec=elapsed,
        )
        logger.info(
            "Indexing complete: %d detections, %d tracks, %d occurrences in %.2fs",
            total_detections, len(tracks), total_occurrences, elapsed,
        )

        return VehicleIndex(
            video_path=video_path,
            fps=video_info.fps,
            frame_count=video_info.frame_count,
            duration_sec=video_info.duration_sec,
            tracks=tracks,
            stats=stats,
        )

    def _finalize_tracks(self, track_states: Dict[int, TrackState]):
        tracks: Dict[int, TrackRecord] = {}
        total_occurrences = 0

        for track_id, state in track_states.items():
            segments = state.finalize_segments()
            if not segments:
                continue

            occurrences: List[Occurrence] = []
            for segment_idx, segment in enumerate(segments):
                representative_path = self._save_representative_crop(
                    track_id, segment_idx, segment.get("best_crop")
                )
                occurrences.append(
                    Occurrence(
                        track_id=track_id,
                        vehicle_class=state.majority_class,
                        color=state.cached_color,
                        color_confidence=state.cached_color_confidence,
                        start_time=segment["start_time"],
                        end_time=segment["end_time"],
                        representative_frame_path=representative_path,
                        representative_confidence=segment["best_confidence"],
                        detection_count=segment["detection_count"],
                    )
                )

            tracks[track_id] = TrackRecord(
                track_id=track_id,
                vehicle_class=state.majority_class,
                color=state.cached_color,
                color_confidence=state.cached_color_confidence,
                occurrences=occurrences,
            )
            total_occurrences += len(occurrences)

        return tracks, total_occurrences

    def _save_representative_crop(self, track_id: int, occurrence_idx: int, crop) -> Optional[str]:
        if crop is None or crop.size == 0:
            return None

        filename = f"track_{track_id}_occ_{occurrence_idx + 1}.jpg"
        out_path = self._crops_dir / filename
        cv2.imwrite(str(out_path), crop, [cv2.IMWRITE_JPEG_QUALITY, config.JPEG_QUALITY])
        return str(out_path)

    def _save_debug_frame(self, frame, frame_idx: int, annotations) -> None:
        annotated = draw_debug_frame(frame, annotations)
        out_path = self._debug_dir / f"frame_{frame_idx:06d}.jpg"
        cv2.imwrite(str(out_path), annotated, [cv2.IMWRITE_JPEG_QUALITY, config.JPEG_QUALITY])
