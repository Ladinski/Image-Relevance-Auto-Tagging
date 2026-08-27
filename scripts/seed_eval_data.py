import json
from pathlib import Path

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.image import Image
from app.models.post import Post


IMAGES_FILE = Path("data/seed/images.json")
POSTS_FILE = Path("data/seed/posts.json")


def load_json(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def seed_images(db):
    images = load_json(IMAGES_FILE)

    for item in images:
        existing = db.scalar(
            select(Image).where(
                Image.file_path == item["file_path"]
            )
        )

        if existing is not None:
            print(
                f"Skipping existing image: "
                f"{item['filename']}"
            )
            continue

        image = Image(
            filename=item["filename"],
            file_path=item["file_path"],
            processing_status="pending",
        )

        db.add(image)

        print(
            f"Added image: {item['filename']}"
        )

    db.commit()


def seed_posts(db):
    posts = load_json(POSTS_FILE)

    for item in posts:
        existing = db.scalar(
            select(Post).where(
                Post.title == item["title"]
            )
        )

        if existing is not None:
            print(
                f"Skipping existing post: "
                f"{item['title']}"
            )
            continue

        post = Post(
            title=item["title"],
            content=item["content"],
        )

        db.add(post)

        print(
            f"Added post: {item['title']}"
        )

    db.commit()


def main():
    db = SessionLocal()

    try:
        seed_images(db)
        seed_posts(db)

    finally:
        db.close()

    print()
    print("Evaluation seed data complete.")


if __name__ == "__main__":
    main()