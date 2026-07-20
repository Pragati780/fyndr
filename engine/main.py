#!/usr/bin/env python3
"""
Vehicle Attribute Retrieval System — CLI entry point.

Subcommands
-----------
index   Process a video once (detect + track + extract attributes) and
        cache the result as a `VehicleIndex` JSON file on disk.
query   Answer a natural-language query against an already-built index
        with zero video re-processing.
run     Convenience command: index the video (if needed) and immediately
        answer a query in one shot.

Examples
--------
    python main.py index --video input.mp4 --index-out data/index/input.json
    python main.py query --index data/index/input.json --query "white car"
    python main.py run --video input.mp4 --query "red truck" --debug
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import config
from core.attributes.color_extractor import HSVColorExtractor
from core.detector.yolov8_detector import YOLOv8Detector
from core.index.serializer import load_index, save_index
from core.index.vehicle_index import VehicleIndex
from core.matching.matcher import StructuredMatcher
from core.pipeline.indexer import VideoIndexer
from core.pipeline.retrieval_pipeline import RetrievalPipeline
from core.query.parser import QueryParser
from core.tracker.bytetrack_tracker import ByteTrackTracker
from output.formatter.console_formatter import build_console_report
from output.formatter.json_formatter import build_json_report
from output.writer import write_json_report
from utils.logger import setup_logging

logger = logging.getLogger(__name__)


def _default_index_path(video_path: str) -> str:
    stem = Path(video_path).stem
    return str(Path(config.DEFAULT_INDEX_DIR) / f"{stem}.json")


def _build_indexer(args: argparse.Namespace) -> VideoIndexer:
    detector = YOLOv8Detector(weights=args.weights, confidence_threshold=args.confidence)
    tracker = ByteTrackTracker()
    color_extractor = HSVColorExtractor()

    return VideoIndexer(
        detector=detector,
        tracker=tracker,
        color_extractor=color_extractor,
        crops_dir=args.crops_dir,
        debug=args.debug,
        debug_dir=args.debug_dir,
        gap_tolerance_sec=args.gap_tolerance,
        min_duration_sec=args.min_duration,
    )


def _run_index(args: argparse.Namespace) -> VehicleIndex:
    indexer = _build_indexer(args)
    index = indexer.index(args.video)
    index_out = args.index_out or _default_index_path(args.video)
    save_index(index, index_out)
    logger.info("Index written to %s", index_out)
    return index


def _run_query(index: VehicleIndex, query: str, args: argparse.Namespace) -> int:
    pipeline = RetrievalPipeline(parser=QueryParser(), matcher=StructuredMatcher())
    result = pipeline.retrieve(index, query)

    print(build_console_report(result))

    if args.json_out:
        report = build_json_report(result)
        write_json_report(report, args.json_out)
        logger.info("JSON report written to %s", args.json_out)

    return 0 if result.occurrences else 1


def cmd_index(args: argparse.Namespace) -> int:
    _run_index(args)
    return 0


def cmd_query(args: argparse.Namespace) -> int:
    index = load_index(args.index)
    return _run_query(index, args.query, args)


def cmd_run(args: argparse.Namespace) -> int:
    index = _run_index(args)
    return _run_query(index, args.query, args)


def _add_common_indexing_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--video", required=True, help="Path to the input video file.")
    parser.add_argument("--weights", default=config.YOLOV8_WEIGHTS, help="YOLOv8 checkpoint to use.")
    parser.add_argument("--confidence", type=float, default=config.DETECTOR_CONFIDENCE_THRESHOLD,
                         help="Minimum detector confidence.")
    parser.add_argument("--crops-dir", default=config.DEFAULT_CROPS_DIR,
                         help="Directory to save representative vehicle crops.")
    parser.add_argument("--debug", action="store_true",
                         help="Save annotated debug frames (bbox, track ID, color, confidence).")
    parser.add_argument("--debug-dir", default=config.DEFAULT_DEBUG_DIR,
                         help="Directory to save debug frames.")
    parser.add_argument("--gap-tolerance", type=float,
                         default=config.AggregationConfig().gap_tolerance_sec,
                         help="Max gap (sec) bridging a single occurrence across missed detections.")
    parser.add_argument("--min-duration", type=float,
                         default=config.AggregationConfig().min_duration_sec,
                         help="Minimum occurrence duration (sec) to be reported.")


def _add_common_query_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--query", required=True, help='Natural language query, e.g. "white car".')
    parser.add_argument("--json-out", default=None, help="Optional path to write the JSON report.")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vehicle-retrieval",
        description="Search a video for vehicles matching a natural-language query.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    index_parser = subparsers.add_parser("index", help="Index a video (run once).")
    _add_common_indexing_args(index_parser)
    index_parser.add_argument("--index-out", default=None,
                               help="Where to save the index JSON (default: data/index/<video-name>.json).")
    index_parser.set_defaults(func=cmd_index)

    query_parser = subparsers.add_parser("query", help="Query an already-built index.")
    query_parser.add_argument("--index", required=True, help="Path to a previously saved index JSON file.")
    _add_common_query_args(query_parser)
    query_parser.set_defaults(func=cmd_query)

    run_parser = subparsers.add_parser("run", help="Index a video and query it in one step.")
    _add_common_indexing_args(run_parser)
    run_parser.add_argument("--index-out", default=None,
                             help="Where to save the index JSON (default: data/index/<video-name>.json).")
    _add_common_query_args(run_parser)
    run_parser.set_defaults(func=cmd_run)

    return parser


def main(argv=None) -> int:
    setup_logging()
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
