from pydantic import BaseModel

from app.schemas.vision import VisionMetadata


class VisionAnalysisResult(BaseModel):
    metadata: VisionMetadata
    input_tokens: int | None = None
    output_tokens: int | None = None