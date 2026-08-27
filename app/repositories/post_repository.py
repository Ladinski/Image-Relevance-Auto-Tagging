from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.post import Post


class PostRepository:
    @staticmethod
    def create(
        db: Session,
        *,
        title: str,
        content: str,
    ) -> Post:
        post = Post(
            title=title,
            content=content,
        )

        db.add(post)
        db.commit()
        db.refresh(post)

        return post

    @staticmethod
    def get_all(db: Session) -> list[Post]:
        statement = select(Post).order_by(Post.id)

        return list(
            db.scalars(statement).all()
        )

    @staticmethod
    def get_by_id(
        db: Session,
        post_id: int,
    ) -> Post | None:
        return db.get(Post, post_id)