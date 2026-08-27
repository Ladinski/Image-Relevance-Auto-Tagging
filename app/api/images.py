from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.image_repository import ImageRepository
from app.schemas.image import ImageCreate, ImageResponse


router = APIRouter(
    prefix="/images",
    tags=["Images"],
)


@router.post(
    "",
    response_model=ImageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_image(
    payload: ImageCreate,
    db: Session = Depends(get_db),
):
    return ImageRepository.create(
        db,
        filename=payload.filename,
        file_path=payload.file_path,
    )


@router.get(
    "",
    response_model=list[ImageResponse],
)
def list_images(
    db: Session = Depends(get_db),
):
    return ImageRepository.get_all(db)


@router.get(
    "/{image_id}",
    response_model=ImageResponse,
)
def get_image(
    image_id: int,
    db: Session = Depends(get_db),
):
    image = ImageRepository.get_by_id(
        db,
        image_id,
    )

    if image is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found",
        )

    return image