from openai import OpenAI

from app.core.config import settings


class EmbeddingService:
    def __init__(self):
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured"
            )

        self.client = OpenAI(
            api_key=settings.openai_api_key
        )

    def create_embedding(
        self,
        text: str,
    ) -> tuple[list[float], int | None]:
        cleaned_text = text.strip()

        if not cleaned_text:
            raise ValueError(
                "Cannot create embedding for empty text"
            )

        response = self.client.embeddings.create(
            model=settings.openai_embedding_model,
            input=cleaned_text,
        )

        embedding = response.data[0].embedding

        input_tokens = None

        if response.usage is not None:
            input_tokens = (
                response.usage.prompt_tokens
            )

        return embedding, input_tokens