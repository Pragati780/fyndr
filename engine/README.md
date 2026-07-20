# Vehicle Attribute Retrieval System

A modular video retrieval system that lets a user search a video with a
natural-language query such as `"white car"` or `"blue motorcycle"` and get
back every time interval in which a vehicle matching that description
appears.

This is **not** an object-detection demo. Detection, tracking, attribute
extraction, query parsing, matching and temporal aggregation are all
separate, independently replaceable components, wired together by a thin
pipeline layer.

## Architecture

```
Video ──▶ Detector (YOLOv8) ──▶ Tracker (ByteTrack) ──▶ Attribute Extractor (HSV color)
                                                              │
                                                              ▼
                                                     Track-level Index
                                                     (per-track occurrences,
                                                      color estimate, crops)
                                                              │
Query ──▶ Query Parser ──▶ Structured Matcher ─────────────┘
                                                              │
                                                              ▼
                                                     Retrieval Report
                                                     (JSON + console)
```

The video is indexed **once**. Attribute extraction and occurrence
boundaries are computed at index time and cached to disk. Queries are then
answered purely by structured matching against the cached index — no
re-processing of the video is required per query.

## Project layout

```
vehicle_retrieval/
├── config.py                  Central configuration (thresholds, paths, vocab)
├── main.py                    CLI entry point (index / query / run)
├── core/
│   ├── models/                 Shared dataclasses (Detection, Occurrence, ...)
│   ├── detector/                Detector interface + YOLOv8 implementation
│   ├── tracker/                 Tracker interface + ByteTrack implementation
│   ├── attributes/               Attribute extractor interface + HSV color module
│   ├── query/                     Natural language query parser
│   ├── matching/                   Structured attribute matcher
│   ├── aggregation/                 Temporal aggregation (frames -> occurrences)
│   ├── pipeline/                     Video indexing pipeline + per-track state
│   └── index/                        VehicleIndex data structure + JSON serializer
├── output/
│   ├── formatter/                    JSON + console report formatters
│   └── writer.py                     Writes reports / crops to disk
└── utils/                            Time, video and logging helpers
```

## Usage

```bash
pip install -r requirements.txt

# Step 1: index the video once (detection + tracking + attribute extraction)
python main.py index --video input.mp4 --index-out data/index/input.json --debug

# Step 2: query the cached index as many times as you like
python main.py query --index data/index/input.json --query "white car"
python main.py query --index data/index/input.json --query "blue motorcycle"

# Or do both steps in one shot
python main.py run --video input.mp4 --query "red car"
```

## Extending the system

* **New detector**: implement `core/detector/base.py::VehicleDetector` and
  register it in `config.py`.
* **New tracker**: implement `core/tracker/base.py::VehicleTracker`.
* **New attribute (e.g. vehicle make)**: implement
  `core/attributes/base.py::AttributeExtractor` and add the attribute to the
  `TrackRecord` schema + query parser vocabulary.
* **Learned color classifier**: swap `HSVColorExtractor` for a new class that
  implements the same `ColorExtractor` interface — nothing else changes.
* **New vehicle class**: add it to `config.py::VEHICLE_CLASS_MAP` and the
  query parser synonym table.
