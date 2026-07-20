<div align="center">

# Fyndr — Find Any Vehicle in Any Video, Instantly

### A structured, natural-language retrieval system for video — not a detection demo.

Query a video the way you'd query a database. Get back precise, timestamped occurrences of the vehicle you're looking for — with confidence scores and a representative frame — instead of raw bounding boxes and manual scrubbing.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-3-06B6D4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-00FFFF?logo=yolo&logoColor=black)](https://github.com/ultralytics/ultralytics)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](#license)

If this is useful to you, a star helps others find it too. ⚡

</div>

---

## Contents

- [Why I built this](#why-i-built-this)
- [What it actually does](#what-it-actually-does)
- [Key features](#key-features)
- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Usage walkthrough](#usage-walkthrough)
- [API reference](#api-reference)
- [Configuration](#configuration)
- [Engineering notes](#engineering-notes)
- [Extending the system](#extending-the-system)
- [Roadmap](#roadmap)
- [License](#license)

---

## Why I built this

Locating a specific vehicle in raw footage is still a manual, frame-by-frame task in most pipelines. Object detection alone doesn't solve this — it returns every detection in every frame and leaves the actual search problem to the user.

This project treats video the way a search engine treats a document collection: index it once, then answer structured queries against that index instantly. The output isn't a stream of bounding boxes — it's a clean, ranked list of occurrences with timestamps, confidence scores, and evidence.

```
Query: "blue truck"

Occurrence 1
Vehicle Class : Truck
Attributes    : Blue
Start Time    : 00:14.88
End Time      : 00:15.84
Duration      : 0.96 sec
```

## What it actually does

This is a full-stack **video retrieval system**, engineered as three independently testable layers rather than a single monolithic script. Upload a video, index it once, and query it in plain language from then on — every search returns precise appearance intervals, confidence scores, and a representative frame for the vehicle in question.

The system is split into three independent layers so each can evolve on its own:

| Layer | What it does |
|---|---|
| **[`engine/`](engine)** | Detection (YOLOv8) → tracking (ByteTrack) → attribute extraction (HSV color) → query parsing → structured matching → temporal aggregation. Pure Python, no web framework, fully unit-testable on its own. |
| **`backend/`** | A FastAPI REST API that orchestrates the engine — upload, index, search, serve media — and adds none of its own retrieval logic. |
| **`frontend/`** | A React + Vite + Tailwind single-page app with a video player, search bar and results panel. |

---

## Key features

- **Natural-language search** — query with phrases like `"red car"`, `"black truck"`, `"yellow bus"`, `"blue motorcycle"`, `"green bicycle"`
- **Complete appearance intervals**, not isolated frame hits — brief occlusions and missed detections are bridged automatically
- **Structured attribute matching** (`vehicle_class == X AND color == Y`) — explainable and debuggable, with no embedding-similarity guesswork
- **Dedicated HSV color module** with an honest confidence score — visually ambiguous colors (white/silver/gray) are flagged rather than guessed
- ⚡ **Index once, query forever** — detection, tracking, and color extraction run exactly once per video; every subsequent search is structured filtering against a cached index
- **Representative crops** for every occurrence, selected by highest confidence — not simply the first frame available
- **Click-to-seek video player** — select a result, jump straight to that timestamp
- **Modular by design** — swap the detector, tracker, or color model independently; each sits behind its own interface
- **Debug mode** — optional annotated frames (bounding box, track ID, predicted color, confidence) for diagnosing retrieval errors

---

## Architecture

```
┌──────────────┐        HTTP/REST        ┌──────────────┐        function calls       ┌───────────────────┐
│              │ ───────────────────────▶ │              │ ───────────────────────────▶ │                    │
│    React     │                          │   FastAPI    │                              │  Retrieval Engine  │
│   Frontend   │ ◀─────────────────────── │   Backend    │ ◀─────────────────────────── │   (core/*)         │
│              │      JSON + media        │              │       VehicleIndex           │                    │
└──────────────┘                          └──────────────┘                              └───────────────────┘
```

**Inside the engine**, indexing and querying are deliberately kept apart:

```
Video ──▶ YOLOv8 detect ──▶ ByteTrack ──▶ HSV color extractor (cached per track)
                                                        │
                                             VehicleIndex (JSON, on disk)
                                                        │
Query ──▶ Query Parser ──▶ Structured Matcher ─────────┘
                                                        │
                                                        ▼
                                     Console report / API-friendly JSON
```

Color extraction, temporal aggregation, and occurrence boundaries are all computed **once** at index time and cached — answering a query never re-touches the video.

---

## Tech stack

| Area | Choice |
|---|---|
| Detection | YOLOv8 (Ultralytics), standard COCO vehicle classes |
| Tracking | ByteTrack (via the `supervision` library) |
| Attribute extraction | Custom HSV-based dominant color classifier |
| Query parsing | Lightweight vocabulary + synonym parser (no LLM) |
| Backend | FastAPI, Pydantic v2, Uvicorn |
| Frontend | React 18, Vite, TailwindCSS, Axios, React Router |
| Storage (MVP) | Flat JSON files behind a repository interface (swappable for a real DB) |

---

## Project structure

```
fyndr/
├── engine/                     Independent retrieval engine
│   ├── config.py                 Thresholds, vocab, tunables
│   ├── main.py                     CLI: index / query / run
│   └── core/
│       ├── detector/                YOLOv8 behind a swappable interface
│       ├── tracker/                  ByteTrack behind a swappable interface
│       ├── attributes/                HSV color extractor
│       ├── query/                      Natural-language query parser
│       ├── matching/                    Structured attribute matcher
│       ├── aggregation/                  Frame-level hits → occurrences
│       ├── pipeline/                      Indexing + retrieval orchestration
│       └── index/                          VehicleIndex + JSON (de)serialization
│
├── backend/                    FastAPI web layer
│   └── app/
│       ├── main.py                FastAPI app, middleware, error handlers
│       ├── settings.py              Storage paths, CORS, upload limits
│       ├── routers/                   upload / index / search / media
│       ├── services/                   Thin orchestration over the engine
│       ├── repositories/                JSON-backed video/search stores
│       └── schemas/                       Pydantic request/response models
│
└── frontend/                   React + Vite + Tailwind SPA
    └── src/
        ├── pages/                 UploadPage, WorkspacePage
        ├── components/             Player, search bar, result cards
        └── api/                      Axios client
```

---

## Getting started

### Prerequisites

- Python 3.10+
- Node.js 18+
- A GPU is optional — YOLOv8 and ByteTrack both run on CPU, just at reduced throughput ☕

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API is now live at `http://localhost:8000` — interactive docs at `http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env             # point VITE_API_BASE_URL elsewhere if not localhost:8000
npm run dev
```

Open `http://localhost:5173` and you're in.

### 3. (Optional) Engine only, via CLI

The engine works standalone — no backend or frontend required:

```bash
cd engine
pip install -r requirements.txt
python main.py run --video input.mp4 --query "white car"
```

---

## Usage walkthrough

1. **Upload** a video on the landing page (drag-and-drop or click to browse).
2. Click **Run indexing** — this runs detection, tracking, and color extraction once, then shows you total detections/tracks/occurrences when it's done.
3. You land in the **workspace**: a video player, a search bar (with example queries), and a results panel.
4. Search something like `blue truck`. Only genuine matches show up — never a wall of every vehicle detected.
5. Click any result card to **jump the player** straight to that moment.

---

## API reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/upload` | Upload a video (multipart). Returns a `video_id`. |
| `POST` | `/index` | Run indexing on an uploaded video. Returns detection/track/occurrence counts and processing time. |
| `POST` | `/search` | Run a natural-language query against an indexed video. Returns only matching occurrences. |
| `GET` | `/results/{search_id}` | Re-fetch a previous search's results. |
| `GET` | `/video/{video_id}` | Stream the uploaded video (HTTP Range-enabled, for player seeking). |
| `GET` | `/crops/{video_id}/{filename}` | Serve a representative occurrence crop. |
| `GET` | `/health` | Health check. |

<details>
<summary><strong>Example: <code>POST /search</code></strong></summary>

**Request**

```json
{
  "video_id": "vid_3f9a1c2b4e8d",
  "query": "blue truck"
}
```

**Response**

```json
{
  "search_id": "srch_7a2b1c0d9e4f",
  "video_id": "vid_3f9a1c2b4e8d",
  "query": "blue truck",
  "parsed_vehicle_type": "truck",
  "parsed_color": "blue",
  "total_matches": 1,
  "results": [
    {
      "occurrence_id": 1,
      "track_id": 53,
      "vehicle_class": "Truck",
      "attributes": { "color": "Blue" },
      "confidence": 0.88,
      "color_confidence": 0.79,
      "start_time": "00:14.88",
      "end_time": "00:15.84",
      "start_time_sec": 14.88,
      "end_time_sec": 15.84,
      "duration": "0.96 sec",
      "representative_frame": "/crops/vid_3f9a1c2b4e8d/track_53_occ_1.jpg"
    }
  ],
  "vehicles_detected": 512,
  "vehicle_tracks": 18,
  "processing_time_sec": 0.004
}
```

</details>

Full interactive schemas for every endpoint are available at `/docs` (Swagger UI) once the backend is running.

---

## Configuration

Backend settings live in `backend/app/settings.py` and can be overridden via environment variables (prefix `VRA_`):

```bash
VRA_CORS_ALLOWED_ORIGINS='["http://localhost:5173","https://your-frontend.example.com"]'
VRA_STORAGE_ROOT=/data/vehicle-retrieval
VRA_MAX_UPLOAD_SIZE_MB=2048
```

Engine-side tuning (detector confidence, color vocabulary, gap tolerance for occurrence merging, etc.) lives in `engine/config.py`.

Frontend API base URL is set via `frontend/.env`:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

---

## Engineering notes

A few deliberate design decisions worth understanding before diving into the code:

- **No single foundation model does everything.** Detection, tracking, color extraction, and matching are separate, purpose-built components — each swappable without touching the others.
- **Color is not left to CLIP/SigLIP embeddings.** A dedicated HSV-based extractor returns a confidence score alongside the color, and openly downgrades confidence for visually ambiguous cases (white vs. silver vs. gray) instead of forcing a guess.
- **Matching is structured, not similarity-based.** `vehicle_class == X AND color == Y` is explicit and debuggable — there's no ranking by embedding distance to second-guess.
- **Indexing and querying are separated on purpose.** The expensive work (detection, tracking, attribute extraction, occurrence-boundary computation) happens once per video and is cached; every query after that is cheap, structured filtering.
- **Caching is per-track, not global.** Once a tracked vehicle's color is confidently known, it's rechecked only periodically — not recomputed on every frame — while confidence and cache staleness are both tracked explicitly.

---

## Extending the system

The architecture was built with these additions in mind, without changing the API surface. If you want to contribute, these are great places to start:

- **New attributes** — vehicle make, model, brand, license-plate OCR, direction of motion, speed estimation. Add a new extractor behind `engine/core/attributes/`, thread it through `VideoIndexer`, extend `TrackRecord`/`Occurrence`, and add the field to the `attributes` object already returned by `/search`.
- **Learned color classifier** — implement the same `ColorExtractor` interface as `HSVColorExtractor`; nothing else changes.
- **Real database** — implement `VideoRepository` / `SearchRepository` (`backend/app/repositories/base.py`) against Postgres/Mongo/etc. and swap the provider in `backend/app/dependencies.py`.
- **Multiple videos, search history, user accounts** — the repository layer already keys everything by `video_id` / `search_id`; add a `user_id` at the repository boundary.
- **Cloud deployment** — `backend/app/settings.py` centralizes storage paths and CORS origins; point `storage_root` at a mounted volume or object-storage adapter and set `VRA_CORS_ALLOWED_ORIGINS` for your deployed frontend.

---

## Roadmap

- [ ] Vehicle make / model / brand classification
- [ ] License plate recognition
- [ ] Direction-of-motion and speed estimation
- [ ] Learned color classifier as a drop-in `ColorExtractor`
- [ ] Multi-video batch search
- [ ] User accounts + search history
- [ ] Dockerized deployment (`docker-compose up`)

---

## Contributing

Issues and pull requests are welcome — bug reports, new attribute extractors, or questions about the architecture all help. See [Extending the system](#extending-the-system) above for the intended entry points.

## License

MIT — see [`LICENSE`](LICENSE).

<div align="center">

Built with a focus on clean architecture and explainable retrieval, not black-box magic.

</div>