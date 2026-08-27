from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ImageCreate(BaseModel):
    filename: str = Field(
        min_length=1,
        max_length=255,
    )

    file_path: str = Field(
        min_length=1,
        max_length=500,
    )


class ImageMetadataResponse(BaseModel):
    subject: str
    category: str
    attributes: list[str]
    caption: str
    confidence: float
    needs_review: bool

    model_config = ConfigDict(
        from_attributes=True
    )


class ImageResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    processing_status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class ImageDetailResponse(ImageResponse):
    metadata_record: ImageMetadataResponse | None = None