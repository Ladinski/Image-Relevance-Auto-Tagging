from sqlalchemy.orm import Session

from app.core.config import settings
from app.repositories.image_metadata_repository import (
    ImageMetadataRepository,
)
from app.repositories.image_repository import (
    ImageRepository,
)
from app.services.vision_service import (
    VisionService,
)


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
            raise ValueError(
                "Image not found"
            )

        image.processing_status = "processing"
        db.commit()

        try:
            metadata = (
                self.vision_service.analyze_image(
                    image.file_path
                )
            )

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

            image.processing_status = (
                "needs_review"
                if needs_review
                else "completed"
            )

            db.commit()
            db.refresh(image)

            return metadata

        except Exception:
            image.processing_status = "failed"
            db.commit()
            raise