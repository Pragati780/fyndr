"""
FastAPI application entry point.

Run with:
    uvicorn app.main:app --reload --port 8000

This module only wires things together: middleware, routers and error
handling. All actual logic lives in `app/services/*` (backend orchestration)
and `engine/*` (the retrieval engine itself, untouched).
"""
from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.exceptions import AppError
from app.logging_config import RequestLoggingMiddleware, setup_logging
from app.routers import indexing, media, search, upload
from app.schemas.common import HealthResponse
from app.settings import settings

setup_logging()
logger = logging.getLogger("vehicle_retrieval_backend")

app = FastAPI(
    title="Vehicle Attribute Retrieval API",
    description=(
        "REST API wrapping an independent vehicle detection/tracking/"
        "attribute-retrieval engine. Upload a video, index it once, then "
        "run natural-language searches such as 'blue truck' or 'white car'."
    ),
    version="1.0.0",
)

# --------------------------------------------------------------------------- #
# Middleware
# --------------------------------------------------------------------------- #
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Range", "Content-Length", "X-Request-ID"],
)
app.add_middleware(RequestLoggingMiddleware)


# --------------------------------------------------------------------------- #
# Error handling — every AppError subclass maps to a clean {"detail": ...}
# JSON body with the right status code, instead of leaking stack traces.
# --------------------------------------------------------------------------- #
@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(Exception)
def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error while processing %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


# --------------------------------------------------------------------------- #
# Routers
# --------------------------------------------------------------------------- #
app.include_router(upload.router)
app.include_router(indexing.router)
app.include_router(search.router)
app.include_router(media.router)


@app.get("/health", response_model=HealthResponse, tags=["health"])
def health_check() -> HealthResponse:
    return HealthResponse(status="ok")
