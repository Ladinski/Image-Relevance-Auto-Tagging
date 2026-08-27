from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SuggestionResponse(BaseModel):
    id: int
    post_id: int
    image_id: int
    similarity_score: float
    guard_status: str
    rejection_reason: str | None
    review_status: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class MatchCandidateResponse(BaseModel):
    suggestion_id: int
    image_id: int
    subject: str
    category: str
    similarity_score: float
    guard_status: str
    reason: str


class MatchResponse(BaseModel):
    post_id: int
    status: str
    selected_image_id: int | None
    results: list[MatchCandidateResponse]