from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.suggestion_repository import (
    SuggestionRepository,
)
from app.schemas.suggestion import SuggestionResponse


router = APIRouter(
    prefix="/suggestions",
    tags=["Suggestions"],
)


@router.get(
    "/{suggestion_id}",
    response_model=SuggestionResponse,
)
def get_suggestion(
    suggestion_id: int,
    db: Session = Depends(get_db),
):
    suggestion = SuggestionRepository.get_by_id(
        db,
        suggestion_id,
    )

    if suggestion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Suggestion not found",
        )

    return suggestion


@router.post(
    "/{suggestion_id}/approve",
    response_model=SuggestionResponse,
)
def approve_suggestion(
    suggestion_id: int,
    db: Session = Depends(get_db),
):
    suggestion = SuggestionRepository.get_by_id(
        db,
        suggestion_id,
    )

    if suggestion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Suggestion not found",
        )

    if suggestion.guard_status != "accepted":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Rejected suggestions cannot be approved."
            ),
        )

    return (
        SuggestionRepository.update_review_status(
            db,
            suggestion=suggestion,
            review_status="approved",
        )
    )


@router.post(
    "/{suggestion_id}/reject",
    response_model=SuggestionResponse,
)
def reject_suggestion(
    suggestion_id: int,
    db: Session = Depends(get_db),
):
    suggestion = SuggestionRepository.get_by_id(
        db,
        suggestion_id,
    )

    if suggestion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Suggestion not found",
        )

    return (
        SuggestionRepository.update_review_status(
            db,
            suggestion=suggestion,
            review_status="rejected",
        )
    )