from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.image_embedding import ImageEmbedding


class ImageEmbeddingRepository:
    @staticmethod
    def create_or_update(
        db: Session,
        *,
        image_id: int,
        embedding: list[float],
    ) -> ImageEmbedding:
        statement = select(
            ImageEmbedding
        ).where(
            ImageEmbedding.image_id == image_id
        )

        record = db.scalar(statement)

        if record is None:
            record = ImageEmbedding(
                image_id=image_id,
                embedding=embedding,
            )

            db.add(record)

        else:
            record.embedding = embedding

        db.commit()
        db.refresh(record)

        return record

    @staticmethod
    def get_all(
        db: Session,
    ) -> list[ImageEmbedding]:
        statement = select(
            ImageEmbedding
        ).order_by(
            ImageEmbedding.image_id
        )

        return list(
            db.scalars(statement).all()
        )

    @staticmethod
    def get_by_image_id(
        db: Session,
        image_id: int,
    ) -> ImageEmbedding | None:
        statement = select(
            ImageEmbedding
        ).where(
            ImageEmbedding.image_id == image_id
        )

        return db.scalar(statement)