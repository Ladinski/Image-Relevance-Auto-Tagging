from sqlalchemy.orm import Session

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
from app.repositories.suggestion_repository import (
    SuggestionRepository,
)
from app.services.mismatch_guard import (
    MismatchGuard,
)
from app.services.similarity_service import (
    SimilarityService,
)


class MatchingService:
    @staticmethod
    def rank_images(
        db: Session,
        post_id: int,
    ) -> dict:
        post = PostRepository.get_by_id(
            db,
            post_id,
        )

        if post is None:
            raise ValueError(
                "Post not found"
            )

        post_embedding = (
            PostEmbeddingRepository.get_by_post_id(
                db,
                post_id,
            )
        )

        if post_embedding is None:
            raise ValueError(
                "Post embedding not found"
            )

        image_embeddings = (
            ImageEmbeddingRepository.get_all(db)
        )

        SuggestionRepository.clear_for_post(
            db,
            post_id,
        )

        if not image_embeddings:
            return {
                "post_id": post_id,
                "status": "no_confident_match",
                "selected_image_id": None,
                "results": [],
            }

        image_ids = [
            record.image_id
            for record in image_embeddings
        ]

        metadata_records = (
            ImageMetadataRepository.get_by_image_ids(
                db,
                image_ids,
            )
        )

        metadata_by_image = {
            record.image_id: record
            for record in metadata_records
        }

        results = []

        for image_embedding in image_embeddings:
            metadata = metadata_by_image.get(
                image_embedding.image_id
            )

            if metadata is None:
                continue

            score = (
                SimilarityService.cosine_similarity(
                    post_embedding.embedding,
                    image_embedding.embedding,
                )
            )

            guard = MismatchGuard.evaluate(
                similarity_score=score,
                image_subject=metadata.subject,
                image_category=metadata.category,
                image_confidence=metadata.confidence,
                post_title=post.title,
                post_content=post.content,
            )

            guard_status = (
                "accepted"
                if guard.accepted
                else "rejected"
            )

            suggestion = (
                SuggestionRepository.create(
                    db,
                    post_id=post_id,
                    image_id=image_embedding.image_id,
                    similarity_score=score,
                    guard_status=guard_status,
                    rejection_reason=(
                        None
                        if guard.accepted
                        else guard.reason
                    ),
                )
            )

            results.append(
                {
                    "suggestion_id": suggestion.id,
                    "image_id": image_embedding.image_id,
                    "subject": metadata.subject,
                    "category": metadata.category,
                    "similarity_score": score,
                    "guard_status": guard_status,
                    "reason": guard.reason,
                }
            )

        results.sort(
            key=lambda item: item["similarity_score"],
            reverse=True,
        )

        accepted_results = [
            item
            for item in results
            if item["guard_status"] == "accepted"
        ]

        selected_image_id = (
            accepted_results[0]["image_id"]
            if accepted_results
            else None
        )

        return {
            "post_id": post_id,
            "status": (
                "match_found"
                if selected_image_id is not None
                else "no_confident_match"
            ),
            "selected_image_id": selected_image_id,
            "results": results,
        }