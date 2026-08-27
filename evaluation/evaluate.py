import json
from pathlib import Path

from app.core.database import SessionLocal
from app.services.matching_service import MatchingService


EVAL_FILE = Path("evaluation/eval_set.json")


def load_eval_set() -> list[dict]:
    with EVAL_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def evaluate() -> None:
    eval_set = load_eval_set()

    if not eval_set:
        raise ValueError(
            "Evaluation dataset is empty"
        )

    db = SessionLocal()

    correct = 0
    evaluated = 0

    try:
        for item in eval_set:
            post_id = item["post_id"]
            expected_image_id = item["expected_image_id"]

            result = MatchingService.rank_images(
                db,
                post_id,
            )

            predicted_image_id = result[
                "selected_image_id"
            ]

            is_correct = (
                predicted_image_id
                == expected_image_id
            )

            if is_correct:
                correct += 1

            evaluated += 1

            print(
                f"Post {post_id}: "
                f"expected={expected_image_id}, "
                f"predicted={predicted_image_id}, "
                f"correct={is_correct}"
            )

    finally:
        db.close()

    precision = (
        correct / evaluated
        if evaluated
        else 0.0
    )

    print()
    print(f"Correct: {correct}/{evaluated}")
    print(
        f"Top-1 Precision: {precision:.3f}"
    )


if __name__ == "__main__":
    evaluate()