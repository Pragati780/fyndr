"""
Simple JSON-file backed repositories.

Good enough for a single-instance MVP, and deliberately isolated behind the
`VideoRepository` / `SearchRepository` interfaces so it can be swapped for a
real database later (see `app/dependencies.py`) without touching routers or
services. A lock guards read-modify-write cycles since FastAPI may serve
requests concurrently on the same event loop / thread pool.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Dict, Optional

from app.repositories.base import SearchRepository, VideoRepository
from app.schemas.search import SearchResponse
from app.schemas.video import VideoRecord


class JsonVideoRepository(VideoRepository):
    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._lock = threading.Lock()
        if not self._db_path.exists():
            self._write({})

    def _read(self) -> Dict[str, dict]:
        with self._db_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data: Dict[str, dict]) -> None:
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._db_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def create(self, record: VideoRecord) -> VideoRecord:
        with self._lock:
            data = self._read()
            data[record.video_id] = record.model_dump()
            self._write(data)
        return record

    def get(self, video_id: str) -> Optional[VideoRecord]:
        with self._lock:
            data = self._read()
        raw = data.get(video_id)
        return VideoRecord(**raw) if raw else None

    def update(self, record: VideoRecord) -> VideoRecord:
        return self.create(record)  # overwrite semantics are identical here

    def all(self) -> Dict[str, VideoRecord]:
        with self._lock:
            data = self._read()
        return {vid: VideoRecord(**raw) for vid, raw in data.items()}


class JsonSearchRepository(SearchRepository):
    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._lock = threading.Lock()
        if not self._db_path.exists():
            self._write({})

    def _read(self) -> Dict[str, dict]:
        with self._db_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data: Dict[str, dict]) -> None:
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._db_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def create(self, record: SearchResponse) -> SearchResponse:
        with self._lock:
            data = self._read()
            data[record.search_id] = record.model_dump()
            self._write(data)
        return record

    def get(self, search_id: str) -> Optional[SearchResponse]:
        with self._lock:
            data = self._read()
        raw = data.get(search_id)
        return SearchResponse(**raw) if raw else None
