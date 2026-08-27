from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.post_repository import PostRepository
from app.schemas.post import PostCreate, PostResponse
from app.services.matching_service import (
    MatchingService,
)
from app.services.semantic_processing_service import (
    SemanticProcessingService,
)

router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
)


@router.post(
    "",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_post(
    payload: PostCreate,
    db: Session = Depends(get_db),
):
    return PostRepository.create(
        db,
        title=payload.title,
        content=payload.content,
    )


@router.get(
    "",
    response_model=list[PostResponse],
)
def list_posts(
    db: Session = Depends(get_db),
):
    return PostRepository.get_all(db)


@router.get(
    "/{post_id}",
    response_model=PostResponse,
)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
):
    post = PostRepository.get_by_id(
        db,
        post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    return post


@router.post(
    "/{post_id}/embed",
)
def embed_post(
    post_id: int,
    db: Session = Depends(get_db),
):
    post = PostRepository.get_by_id(
        db,
        post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    service = SemanticProcessingService()

    embedding = service.embed_post(
        db,
        post_id,
    )

    return {
        "post_id": post_id,
        "dimensions": len(embedding),
        "status": "embedded",
    }



@router.get(
    "/{post_id}/images",
)
def get_ranked_images(
    post_id: int,
    db: Session = Depends(get_db),
):
    post = PostRepository.get_by_id(
        db,
        post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    try:
        return MatchingService.rank_images(
            db,
            post_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc