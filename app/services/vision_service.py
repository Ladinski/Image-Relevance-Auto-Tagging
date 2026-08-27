from pathlib import Path

from openai import OpenAI

from app.core.config import settings
from app.schemas.vision import VisionMetadata


class VisionService:
    def __init__(self):
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured"
            )

        self.client = OpenAI(
            api_key=settings.openai_api_key
        )

    def analyze_image(
        self,
        image_path: str,
    ) -> VisionMetadata:
        path = Path(image_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        if path.suffix.lower() not in {
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".gif",
        }:
            raise ValueError(
                f"Unsupported image type: {path.suffix}"
            )

        with path.open("rb") as image_file:
            uploaded_file = self.client.files.create(
                file=image_file,
                purpose="vision",
            )

        response = self.client.responses.create(
            model=settings.openai_vision_model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": (
                                "Analyze this image for a content "
                                "matching system. Identify the primary "
                                "subject and return factual metadata. "
                                "Do not invent details that are not "
                                "clearly visible."
                            ),
                        },
                        {
                            "type": "input_image",
                            "file_id": uploaded_file.id,
                        },
                    ],
                }
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "vision_metadata",
                    "strict": True,
                    "schema": VisionMetadata.model_json_schema(),
                }
            },
        )

        if not response.output_text:
            raise ValueError(
                "Vision model returned an empty response"
            )

        return VisionMetadata.model_validate_json(
            response.output_text
        )