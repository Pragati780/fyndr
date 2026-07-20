"""Logging setup for the backend, plus a request-logging ASGI middleware."""
from __future__ import annotations

import logging
import sys
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = logging.getLogger("vehicle_retrieval_backend")


def setup_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger()
    if root.handlers:
        return

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(
        logging.Formatter("[%(asctime)s] [%(levelname)s] %(name)s: %(message)s")
    )
    root.addHandler(handler)
    root.setLevel(level)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Logs every request with a correlation ID, method, path, status and latency."""

    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())[:8]
        start = time.time()
        logger.info("[%s] --> %s %s", request_id, request.method, request.url.path)

        try:
            response = await call_next(request)
        except Exception:
            elapsed_ms = (time.time() - start) * 1000
            logger.exception("[%s] <-- %s %s failed after %.1fms",
                              request_id, request.method, request.url.path, elapsed_ms)
            raise

        elapsed_ms = (time.time() - start) * 1000
        logger.info("[%s] <-- %s %s %d (%.1fms)",
                     request_id, request.method, request.url.path,
                     response.status_code, elapsed_ms)
        response.headers["X-Request-ID"] = request_id
        return response
