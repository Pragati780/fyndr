"""
Backend configuration.

Deliberately separate from `engine/config.py` — that file tunes the
retrieval engine itself (detector thresholds, color vocab, aggregation
tolerances) and is owned by the engine. This file only configures the web
layer wrapped around it (storage locations, CORS, upload limits).
"""
from __future__ import annotations

from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ------------------------------------------------------------------ #
    # Storage layout
    # ------------------------------------------------------------------ #
    #: Root directory for everything the backend persists to disk.
    storage_root: Path = Path(__file__).resolve().parent.parent / "storage"

    @property
    def uploads_dir(self) -> Path:
        return self.storage_root / "uploads"

    @property
    def crops_dir(self) -> Path:
        return self.storage_root / "crops"

    @property
    def index_dir(self) -> Path:
        return self.storage_root / "index"

    @property
    def debug_dir(self) -> Path:
        return self.storage_root / "debug"

    @property
    def db_dir(self) -> Path:
        return self.storage_root / "db"

    # ------------------------------------------------------------------ #
    # Upload limits
    # ------------------------------------------------------------------ #
    max_upload_size_mb: int = 1024
    allowed_video_extensions: List[str] = [".mp4", ".mov", ".avi", ".mkv", ".webm"]

    # ------------------------------------------------------------------ #
    # CORS — the Vite dev server defaults to 5173; add your deployed
    # frontend origin(s) here (or via the CORS_ALLOWED_ORIGINS env var,
    # comma-separated) when you deploy.
    # ------------------------------------------------------------------ #
    cors_allowed_origins: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # ------------------------------------------------------------------ #
    # Indexing defaults (passed through to the engine's VideoIndexer)
    # ------------------------------------------------------------------ #
    debug_mode_default: bool = False

    model_config = SettingsConfigDict(env_prefix="VRA_")  # e.g. VRA_STORAGE_ROOT, VRA_CORS_ALLOWED_ORIGINS

    def ensure_directories(self) -> None:
        for path in (self.uploads_dir, self.crops_dir, self.index_dir,
                     self.debug_dir, self.db_dir):
            path.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
