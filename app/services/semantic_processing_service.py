from sqlalchemy.orm import Session

from app.core.config import settings
from app.repositories.ai_call_log_repository import (
    AICallLogRepository,
)
from app.repositories.image_embedding_repository import (
    ImageEmbeddingRepository,
)
from app.repositories.image_metadata_repository import (
    ImageMetadataRepository,
)
from app.repositories.post_embedding_repository import (
    PostEmbeddingRepository,
)
from app.repositories.post_repository import (
    PostRepository,
)
from app.services.cost_service import CostService
from app.services.embedding_service import EmbeddingService


class SemanticProcessingService:
    def __init__(self):
        self.embedding_service = EmbeddingService()

    def embed_image(
        self,
        db: Session,
        image_id: int,
    ):
        metadata = (
            ImageMetadataRepository.get_by_image_id(
                db,
                image_id,
            )
        )

        if metadata is None:
            raise ValueError(
                "Image metadata not found"
            )

        existing_embedding = (
            ImageEmbeddingRepository.get_by_image_id(
                db,
                image_id,
            )
        )

        if existing_embedding is not None:
            return existing_embedding.embedding

        embedding, input_tokens = (
            self.embedding_service.create_embedding(
                metadata.caption
            )
        )

        ImageEmbeddingRepository.create_or_update(
            db,
            image_id=image_id,
            embedding=embedding,
        )

        cost = (
            CostService.estimate_embedding_cost(
                input_tokens
            )
        )

        AICallLogRepository.create(
            db,
            operation="image_embedding",
            model=settings.openai_embedding_model,
            input_reference=str(image_id),
            input_tokens=input_tokens,
            output_tokens=None,
            estimated_cost=cost,
            status="success",
        )

        return embedding

    def embed_post(
        self,
        db: Session,
        post_id: int,
    ):
        post = PostRepository.get_by_id(
            db,
            post_id,
        )

        if post is None:
            raise ValueError(
                "Post not found"
            )

        existing_embedding = (
            PostEmbeddingRepository.get_by_post_id(
                db,
                post_id,
            )
        )

        if existing_embedding is not None:
            return existing_embedding.embedding

        text = f"{post.title}\n\n{post.content}"

        embedding, input_tokens = (
            self.embedding_service.create_embedding(
                text
            )
        )

        PostEmbeddingRepository.create_or_update(
            db,
            post_id=post_id,
            embedding=embedding,
        )

        cost = (
            CostService.estimate_embedding_cost(
                input_tokens
            )
        )

        AICallLogRepository.create(
            db,
            operation="post_embedding",
            model=settings.openai_embedding_model,
            input_reference=str(post_id),
            input_tokens=input_tokens,
            output_tokens=None,
            estimated_cost=cost,
            status="success",
        )

        return embedding