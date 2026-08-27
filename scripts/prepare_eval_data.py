from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.image import Image
from app.models.image_embedding import ImageEmbedding
from app.models.post import Post
from app.models.post_embedding import PostEmbedding
from app.services.image_processing_service import ImageProcessingService
from app.services.semantic_processing_service import SemanticProcessingService


def process_images(db):
    image_processing = ImageProcessingService()
    semantic_processing = SemanticProcessingService()

    images = list(
        db.scalars(
            select(Image).order_by(Image.id)
        ).all()
    )

    print()
    print("Processing images")
    print("-----------------")

    for image in images:
        try:
            if image.processing_status != "completed":
                print(
                    f"[vision] {image.id}: {image.filename}"
                )

                image_processing.process_image(
                    db,
                    image.id,
                )

            existing_embedding = db.scalar(
                select(ImageEmbedding).where(
                    ImageEmbedding.image_id
                    == image.id
                )
            )

            if existing_embedding is None:
                print(
                    f"[embedding] {image.id}: "
                    f"{image.filename}"
                )

                semantic_processing.embed_image(
                    db,
                    image.id,
                )

            else:
                print(
                    f"[skip] {image.id}: "
                    f"{image.filename}"
                )

        except Exception as exc:
            print(
                f"[failed] image {image.id}: {exc}"
            )


def process_posts(db):
    semantic_processing = (
        SemanticProcessingService()
    )

    posts = list(
        db.scalars(
            select(Post).order_by(Post.id)
        ).all()
    )

    print()
    print("Processing posts")
    print("----------------")

    for post in posts:
        try:
            existing_embedding = db.scalar(
                select(PostEmbedding).where(
                    PostEmbedding.post_id
                    == post.id
                )
            )

            if existing_embedding is not None:
                print(
                    f"[skip] {post.id}: "
                    f"{post.title}"
                )

                continue

            print(
                f"[embedding] {post.id}: "
                f"{post.title}"
            )

            semantic_processing.embed_post(
                db,
                post.id,
            )

        except Exception as exc:
            print(
                f"[failed] post {post.id}: {exc}"
            )


def main():
    db = SessionLocal()

    try:
        process_images(db)
        process_posts(db)

    finally:
        db.close()

    print()
    print("Evaluation data preparation complete.")


if __name__ == "__main__":
    main()