import json
from pathlib import Path

from app.core.database import SessionLocal
from app.services.matching_service import MatchingService


EVAL_FILE = Path("evaluation/eval_set.json")


def main():
    with EVAL_FILE.open("r", encoding="utf-8") as file:
        eval_set = json.load(file)

    db = SessionLocal()

    try:
        for item in eval_set:
            post_id = item["post_id"]
            expected_image_id = item["expected_image_id"]

            result = MatchingService.rank_images(
                db,
                post_id,
            )

            print()
            print("=" * 80)
            print(
                f"POST {post_id} | "
                f"EXPECTED IMAGE {expected_image_id}"
            )
            print(
                f"STATUS: {result['status']} | "
                f"SELECTED: {result['selected_image_id']}"
            )
            print("-" * 80)

            for candidate in result["results"]:
                marker = (
                    "<-- EXPECTED"
                    if candidate["image_id"]
                    == expected_image_id
                    else ""
                )

                print(
                    f"Image {candidate['image_id']:>2} | "
                    f"{candidate['subject']:<20} | "
                    f"score={candidate['similarity_score']:.4f} | "
                    f"{candidate['guard_status']:<8} | "
                    f"{candidate['reason']} "
                    f"{marker}"
                )

    finally:
        db.close()


if __name__ == "__main__":
    main()