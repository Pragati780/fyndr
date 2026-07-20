"""
Serialize / deserialize a `VehicleIndex` to disk as JSON.

Persisting the index is what lets `main.py query` answer any number of
queries against an already-indexed video without ever touching the video
file (or the detector/tracker) again.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from core.index.vehicle_index import IndexingStats, VehicleIndex
from core.models.data_classes import Occurrence, TrackRecord


def _occurrence_to_dict(occ: Occurrence) -> Dict[str, Any]:
    return {
        "track_id": occ.track_id,
        "vehicle_class": occ.vehicle_class,
        "color": occ.color,
        "color_confidence": occ.color_confidence,
        "start_time": occ.start_time,
        "end_time": occ.end_time,
        "representative_frame_path": occ.representative_frame_path,
        "representative_confidence": occ.representative_confidence,
        "detection_count": occ.detection_count,
    }


def _occurrence_from_dict(d: Dict[str, Any]) -> Occurrence:
    return Occurrence(
        track_id=d["track_id"],
        vehicle_class=d["vehicle_class"],
        color=d["color"],
        color_confidence=d["color_confidence"],
        start_time=d["start_time"],
        end_time=d["end_time"],
        representative_frame_path=d.get("representative_frame_path"),
        representative_confidence=d["representative_confidence"],
        detection_count=d["detection_count"],
    )


def _track_record_to_dict(track: TrackRecord) -> Dict[str, Any]:
    return {
        "track_id": track.track_id,
        "vehicle_class": track.vehicle_class,
        "color": track.color,
        "color_confidence": track.color_confidence,
        "occurrences": [_occurrence_to_dict(o) for o in track.occurrences],
    }


def _track_record_from_dict(d: Dict[str, Any]) -> TrackRecord:
    return TrackRecord(
        track_id=d["track_id"],
        vehicle_class=d["vehicle_class"],
        color=d["color"],
        color_confidence=d["color_confidence"],
        occurrences=[_occurrence_from_dict(o) for o in d["occurrences"]],
    )


def save_index(index: VehicleIndex, path: str) -> None:
    """Serialize a `VehicleIndex` to a JSON file, creating parent dirs as needed."""
    payload = {
        "video_path": index.video_path,
        "fps": index.fps,
        "frame_count": index.frame_count,
        "duration_sec": index.duration_sec,
        "stats": {
            "total_detections": index.stats.total_detections,
            "total_tracks": index.stats.total_tracks,
            "total_occurrences": index.stats.total_occurrences,
            "indexing_time_sec": index.stats.indexing_time_sec,
        } if index.stats else None,
        "tracks": {
            str(track_id): _track_record_to_dict(track)
            for track_id, track in index.tracks.items()
        },
    }

    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def load_index(path: str) -> VehicleIndex:
    """Load a previously saved `VehicleIndex` from a JSON file."""
    with Path(path).open("r", encoding="utf-8") as f:
        payload = json.load(f)

    stats = None
    if payload.get("stats"):
        stats = IndexingStats(**payload["stats"])

    tracks = {
        int(track_id): _track_record_from_dict(track_dict)
        for track_id, track_dict in payload["tracks"].items()
    }

    return VehicleIndex(
        video_path=payload["video_path"],
        fps=payload["fps"],
        frame_count=payload["frame_count"],
        duration_sec=payload["duration_sec"],
        tracks=tracks,
        stats=stats,
    )
