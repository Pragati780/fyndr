"""Indexing endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.dependencies import get_video_repository
from app.repositories.base import VideoRepository
from app.schemas.video import IndexRequest, IndexResponse
from app.services.indexing_service import IndexingService

router = APIRouter(tags=["indexing"])


@router.post("/index", response_model=IndexResponse)
def index_video(
    request: IndexRequest,
    video_repository: VideoRepository = Depends(get_video_repository),
) -> IndexResponse:
    """
    Run the retrieval engine's indexing pipeline (detect + track + extract
    attributes) on a previously uploaded video. This is a synchronous,
    potentially long-running, CPU/GPU-bound call — FastAPI runs `def`
    path operations in a worker thread so it will not block other requests.
    """
    service = IndexingService(video_repository)
    return service.run_indexing(request)
