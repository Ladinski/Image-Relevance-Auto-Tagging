from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.suggestion import Suggestion


class SuggestionRepository:
    @staticmethod
    def create(
        db: Session,
        *,
        post_id: int,
        image_id: int,
        similarity_score: float,
        guard_status: str,
        rejection_reason: str | None,
    ) -> Suggestion:
        suggestion = Suggestion(
            post_id=post_id,
            image_id=image_id,
            similarity_score=similarity_score,
            guard_status=guard_status,
            rejection_reason=rejection_reason,
            review_status="pending",
        )

        db.add(suggestion)
        db.commit()
        db.refresh(suggestion)

        return suggestion

    @staticmethod
    def get_by_id(
        db: Session,
        suggestion_id: int,
    ) -> Suggestion | None:
        return db.get(
            Suggestion,
            suggestion_id,
        )

    @staticmethod
    def get_by_post_id(
        db: Session,
        post_id: int,
    ) -> list[Suggestion]:
        statement = (
            select(Suggestion)
            .where(
                Suggestion.post_id == post_id
            )
            .order_by(
                Suggestion.similarity_score.desc()
            )
        )

        return list(
            db.scalars(statement).all()
        )

    @staticmethod
    def clear_for_post(
        db: Session,
        post_id: int,
    ) -> None:
        suggestions = (
            SuggestionRepository.get_by_post_id(
                db,
                post_id,
            )
        )

        for suggestion in suggestions:
            db.delete(suggestion)

        db.commit()

    @staticmethod
    def update_review_status(
        db: Session,
        *,
        suggestion: Suggestion,
        review_status: str,
    ) -> Suggestion:
        suggestion.review_status = review_status

        db.commit()
        db.refresh(suggestion)

        return suggestion