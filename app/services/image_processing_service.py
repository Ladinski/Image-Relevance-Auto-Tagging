from sqlalchemy.orm import Session

from app.core.config import settings
from app.repositories.ai_call_log_repository import (
    AICallLogRepository,
)
from app.repositories.image_metadata_repository import (
    ImageMetadataRepository,
)
from app.repositories.image_repository import (
    ImageRepository,
)
from app.services.cost_service import CostService
from app.services.vision_service import VisionService


class ImageProcessingService:
    def __init__(self):
        self.vision_service = VisionService()

    def process_image(
        self,
        db: Session,
        image_id: int,
    ):
        image = ImageRepository.get_by_id(
            db,
            image_id,
        )

        if image is None:
            raise ValueError("Image not found")

        # Idempotency:
        # do not call the vision model again if the image
        # has already been processed successfully.
        if (
            image.processing_status == "completed"
            and image.metadata_record is not None
        ):
            return image.metadata_record

        image.processing_status = "processing"
        db.commit()

        try:
            result = self.vision_service.analyze_image(
                image.file_path
            )

            metadata = result.metadata

            needs_review = (
                metadata.confidence
                < settings.vision_confidence_threshold
            )

            ImageMetadataRepository.create_or_update(
                db,
                image_id=image.id,
                metadata=metadata,
                needs_review=needs_review,
            )

            estimated_cost = (
                CostService.estimate_vision_cost(
                    result.input_tokens,
                    result.output_tokens,
                )
            )

            AICallLogRepository.create(
                db,
                operation="image_analysis",
                model=settings.openai_vision_model,
                input_reference=str(image.id),
                input_tokens=result.input_tokens,
                output_tokens=result.output_tokens,
                estimated_cost=estimated_cost,
                status="success",
            )

            image.processing_status = (
                "needs_review"
                if needs_review
                else "completed"
            )

            db.commit()
            db.refresh(image)

            return metadata

        except Exception as exc:
            db.rollback()

            image = ImageRepository.get_by_id(
                db,
                image_id,
            )

            if image is not None:
                image.processing_status = "failed"
                db.commit()

            AICallLogRepository.create(
                db,
                operation="image_analysis",
                model=settings.openai_vision_model,
                input_reference=str(image_id),
                input_tokens=None,
                output_tokens=None,
                estimated_cost=0.0,
                status="failed",
                error_message=str(exc)[:2000],
            )

            raise