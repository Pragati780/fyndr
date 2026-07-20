"""Search endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.dependencies import get_search_repository, get_video_repository
from app.exceptions import SearchNotFoundError
from app.repositories.base import SearchRepository, VideoRepository
from app.schemas.search import SearchRequest, SearchResponse
from app.services.search_service import SearchService

router = APIRouter(tags=["search"])


def _service(
    video_repository: VideoRepository = Depends(get_video_repository),
    search_repository: SearchRepository = Depends(get_search_repository),
) -> SearchService:
    return SearchService(video_repository, search_repository)


@router.post("/search", response_model=SearchResponse)
def search_video(request: SearchRequest, service: SearchService = Depends(_service)) -> SearchResponse:
    """
    Run a natural-language query against an already-indexed video and return
    only the matching occurrences (never every detected vehicle).
    """
    return service.search(request)


@router.get("/results/{search_id}", response_model=SearchResponse)
def get_search_results(search_id: str, service: SearchService = Depends(_service)) -> SearchResponse:
    """Retrieve a previously run search's results by its `search_id`."""
    result = service.get_previous(search_id)
    if result is None:
        raise SearchNotFoundError(search_id)
    return result
