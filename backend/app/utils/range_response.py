"""
Range-request aware file serving.

Plain `FileResponse` does not let the browser's `<video>` element seek
efficiently. Implementing HTTP Range support (206 Partial Content) lets the
frontend video player jump to an occurrence's timestamp instantly instead of
downloading the whole file first.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from starlette.requests import Request
from starlette.responses import Response, StreamingResponse

_CHUNK_SIZE = 1024 * 1024  # 1 MB
_RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


def range_file_response(request: Request, file_path: Path, media_type: str) -> Response:
    """Serve `file_path`, honoring a `Range` header if present."""
    file_size = file_path.stat().st_size
    range_header = request.headers.get("range")

    if range_header is None:
        return StreamingResponse(
            _iter_file(file_path, 0, file_size - 1),
            media_type=media_type,
            headers={"Accept-Ranges": "bytes", "Content-Length": str(file_size)},
        )

    match = _RANGE_RE.match(range_header)
    if not match:
        return StreamingResponse(
            _iter_file(file_path, 0, file_size - 1),
            media_type=media_type,
            headers={"Accept-Ranges": "bytes", "Content-Length": str(file_size)},
        )

    start_str, end_str = match.groups()
    start = int(start_str) if start_str else 0
    end = int(end_str) if end_str else file_size - 1
    end = min(end, file_size - 1)

    headers = {
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Accept-Ranges": "bytes",
        "Content-Length": str(end - start + 1),
    }
    return StreamingResponse(
        _iter_file(file_path, start, end),
        status_code=206,
        media_type=media_type,
        headers=headers,
    )


def _iter_file(file_path: Path, start: int, end: int):
    with file_path.open("rb") as f:
        f.seek(start)
        remaining = end - start + 1
        while remaining > 0:
            chunk = f.read(min(_CHUNK_SIZE, remaining))
            if not chunk:
                break
            remaining -= len(chunk)
            yield chunk
