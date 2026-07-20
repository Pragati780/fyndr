"""ID generation for videos and searches."""
from __future__ import annotations

import uuid


def new_id(prefix: str) -> str:
    """Generate a short, URL-safe, prefixed unique ID, e.g. `vid_3f9a1c2b`."""
    return f"{prefix}_{uuid.uuid4().hex[:12]}"
