from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.image_metadata import ImageMetadata
from app.schemas.vision import VisionMetadata
from sqlalchemy import select

class ImageMetadataRepository:

    @staticmethod
    def get_by_image_ids(
        db: Session,
        image_ids: list[int],
    ) -> list[ImageMetadata]:
        statement = select(
            ImageMetadata
        ).where(
            ImageMetadata.image_id.in_(image_ids)
        )

        return list(
            db.scalars(statement).all()
        )

    @staticmethod
    def get_by_image_id(
            db: Session,
            image_id: int,
        ) -> ImageMetadata | None:
            statement = select(
                ImageMetadata
            ).where(
                ImageMetadata.image_id == image_id
            )

            return db.scalar(statement)

    @staticmethod
    def create_or_update(
        db: Session,
        *,
        image_id: int,
        metadata: VisionMetadata,
        needs_review: bool,
    ) -> ImageMetadata:

        statement = select(
            ImageMetadata
        ).where(
            ImageMetadata.image_id == image_id
        )

        record = db.scalar(statement)

        if record is None:
            record = ImageMetadata(
                image_id=image_id,
                subject=metadata.subject,
                category=metadata.category,
                attributes=metadata.attributes,
                caption=metadata.caption,
                confidence=metadata.confidence,
                needs_review=needs_review,
            )

            db.add(record)

        else:
            record.subject = metadata.subject
            record.category = metadata.category
            record.attributes = metadata.attributes
            record.caption = metadata.caption
            record.confidence = metadata.confidence
            record.needs_review = needs_review

        db.commit()
        db.refresh(record)

        return record