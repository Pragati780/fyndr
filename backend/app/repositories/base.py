"""
Repository interfaces.

The rest of the backend depends only on these abstractions, never on how
records are actually persisted. Today they're backed by flat JSON files
(`repositories/json_store.py`); swapping in Postgres/Mongo/etc. later means
writing one new class per interface and changing a single wiring point in
`app/dependencies.py` — no router or service code changes.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Optional

from app.schemas.search import SearchResponse
from app.schemas.video import VideoRecord


class VideoRepository(ABC):
    @abstractmethod
    def create(self, record: VideoRecord) -> VideoRecord: ...

    @abstractmethod
    def get(self, video_id: str) -> Optional[VideoRecord]: ...

    @abstractmethod
    def update(self, record: VideoRecord) -> VideoRecord: ...

    @abstractmethod
    def all(self) -> Dict[str, VideoRecord]: ...


class SearchRepository(ABC):
    @abstractmethod
    def create(self, record: SearchResponse) -> SearchResponse: ...

    @abstractmethod
    def get(self, search_id: str) -> Optional[SearchResponse]: ...
