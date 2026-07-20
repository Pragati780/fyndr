"""
Backend application package.

The retrieval engine lives in a sibling directory (`../engine`) rather than
inside the backend, so it stays a completely independent, reusable module
(it also ships its own CLI in `engine/main.py`). Its internal modules use
absolute imports like `from core.detector.base import ...` (written that
way when the engine was its own standalone top-level project), so — rather
than touching a single line of the engine's source — we put both the
project root (so `engine.*` is importable from the backend) AND the
`engine/` directory itself (so the engine's own internal `core.*`/`utils.*`
absolute imports keep resolving exactly as they did standalone) on
`sys.path`.
"""
from __future__ import annotations

import sys
from pathlib import Path

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_PROJECT_ROOT = _BACKEND_DIR.parent
_ENGINE_DIR = _PROJECT_ROOT / "engine"

for _path in (_PROJECT_ROOT, _ENGINE_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
