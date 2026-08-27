from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.image import Image


class ImageRepository:
    @staticmethod
    def create(
        db: Session,
        *,
        filename: str,
        file_path: str,
    ) -> Image:
        image = Image(
            filename=filename,
            file_path=file_path,
            processing_status="pending",
        )

        db.add(image)
        db.commit()
        db.refresh(image)

        return image

    @staticmethod
    def get_all(db: Session) -> list[Image]:
        statement = select(Image).order_by(Image.id)

        return list(
            db.scalars(statement).all()
        )

    @staticmethod
    def get_by_id(
        db: Session,
        image_id: int,
    ) -> Image | None:
        return db.get(Image, image_id)