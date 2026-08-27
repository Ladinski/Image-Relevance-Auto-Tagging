from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.post_embedding import PostEmbedding


class PostEmbeddingRepository:
    @staticmethod
    def create_or_update(
        db: Session,
        *,
        post_id: int,
        embedding: list[float],
    ) -> PostEmbedding:
        statement = select(
            PostEmbedding
        ).where(
            PostEmbedding.post_id == post_id
        )

        record = db.scalar(statement)

        if record is None:
            record = PostEmbedding(
                post_id=post_id,
                embedding=embedding,
            )

            db.add(record)

        else:
            record.embedding = embedding

        db.commit()
        db.refresh(record)

        return record

    @staticmethod
    def get_by_post_id(
        db: Session,
        post_id: int,
    ) -> PostEmbedding | None:
        statement = select(
            PostEmbedding
        ).where(
            PostEmbedding.post_id == post_id
        )

        return db.scalar(statement)