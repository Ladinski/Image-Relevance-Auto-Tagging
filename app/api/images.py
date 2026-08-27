from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.core.database import get_db
from app.services.semantic_processing_service import (
    SemanticProcessingService,
)
from app.repositories.image_repository import ImageRepository
from app.schemas.image import (
    ImageCreate,
    ImageDetailResponse,
    ImageResponse,
)
from app.services.image_processing_service import (
    ImageProcessingService,
)
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    status,
)

router = APIRouter(
    prefix="/images",
    tags=["Images"],
)

def process_batch_background(
    image_ids: list[int],
):
    db = SessionLocal()

    try:
        service = ImageProcessingService()

        for image_id in image_ids:
            try:
                service.process_image(
                    db,
                    image_id,
                )

            except Exception as exc:
                print(
                    f"Failed to process image "
                    f"{image_id}: {exc}"
                )

    finally:
        db.close()

def process_image_background(image_id: int):
    db = SessionLocal()

    try:
        service = ImageProcessingService()

        service.process_image(
            db,
            image_id,
        )

    finally:
        db.close()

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
    response_model=ImageDetailResponse,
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


@router.post(
    "/{image_id}/process",
    response_model=ImageDetailResponse,
)
def process_image(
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

    try:
        service = ImageProcessingService()

        service.process_image(
            db,
            image_id,
        )

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    image = ImageRepository.get_by_id(
        db,
        image_id,
    )

    return image


@router.post(
    "/{image_id}/process-background",
    status_code=status.HTTP_202_ACCEPTED,
)
def process_image_in_background(
    image_id: int,
    background_tasks: BackgroundTasks,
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

    image.processing_status = "pending"
    db.commit()

    background_tasks.add_task(
        process_image_background,
        image_id,
    )

    return {
        "message": "Image processing queued",
        "image_id": image_id,
    }




@router.post(
    "/process-batch",
    status_code=status.HTTP_202_ACCEPTED,
)
def process_image_batch(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    images = ImageRepository.get_all(db)

    image_ids = [
        image.id
        for image in images
        if image.processing_status
        in {
            "pending",
            "failed",
            "needs_review",
        }
    ]

    if not image_ids:
        return {
            "message": "No images require processing",
            "queued": 0,
        }

    for image in images:
        if image.id in image_ids:
            image.processing_status = "pending"

    db.commit()

    background_tasks.add_task(
        process_batch_background,
        image_ids,
    )

    return {
        "message": "Batch processing queued",
        "queued": len(image_ids),
        "image_ids": image_ids,
    }


@router.post(
    "/{image_id}/embed",
)
def embed_image(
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

    try:
        service = SemanticProcessingService()

        embedding = service.embed_image(
            db,
            image_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return {
        "image_id": image_id,
        "dimensions": len(embedding),
        "status": "embedded",
    }