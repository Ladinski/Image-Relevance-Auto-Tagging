from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.ai_call_log import AICallLog
from app.models.image import Image
from app.models.image_metadata import ImageMetadata
from app.models.suggestion import Suggestion


router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


@router.get("/system")
def system_report(
    db: Session = Depends(get_db),
):
    total_images = (
        db.scalar(
            select(func.count(Image.id))
        )
        or 0
    )

    completed_images = (
        db.scalar(
            select(func.count(Image.id)).where(
                Image.processing_status == "completed"
            )
        )
        or 0
    )

    failed_images = (
        db.scalar(
            select(func.count(Image.id)).where(
                Image.processing_status == "failed"
            )
        )
        or 0
    )

    review_images = (
        db.scalar(
            select(
                func.count(ImageMetadata.id)
            ).where(
                ImageMetadata.needs_review.is_(True)
            )
        )
        or 0
    )

    ai_calls = (
        db.scalar(
            select(func.count(AICallLog.id))
        )
        or 0
    )

    failed_ai_calls = (
        db.scalar(
            select(
                func.count(AICallLog.id)
            ).where(
                AICallLog.status == "failed"
            )
        )
        or 0
    )

    total_estimated_cost = (
        db.scalar(
            select(
                func.coalesce(
                    func.sum(
                        AICallLog.estimated_cost
                    ),
                    0.0,
                )
            )
        )
        or 0.0
    )

    pending_suggestions = (
        db.scalar(
            select(
                func.count(Suggestion.id)
            ).where(
                Suggestion.review_status == "pending",
                Suggestion.guard_status == "accepted",
            )
        )
        or 0
    )

    return {
        "images": {
            "total": total_images,
            "completed": completed_images,
            "failed": failed_images,
            "needs_review": review_images,
        },
        "ai": {
            "calls": ai_calls,
            "failed_calls": failed_ai_calls,
            "estimated_cost": float(
                total_estimated_cost
            ),
        },
        "review": {
            "pending_suggestions": (
                pending_suggestions
            ),
        },
    }


@router.get("/failures")
def failure_report(
    db: Session = Depends(get_db),
):
    statement = (
        select(AICallLog)
        .where(
            AICallLog.status == "failed"
        )
        .order_by(
            AICallLog.created_at.desc()
        )
        .limit(50)
    )

    failures = list(
        db.scalars(statement).all()
    )

    return {
        "count": len(failures),
        "failures": [
            {
                "id": failure.id,
                "operation": failure.operation,
                "model": failure.model,
                "input_reference": (
                    failure.input_reference
                ),
                "error_message": (
                    failure.error_message
                ),
                "created_at": (
                    failure.created_at
                ),
            }
            for failure in failures
        ],
    }