from app.core.config import settings
from app.schemas.guard import GuardResult


class MismatchGuard:
    @staticmethod
    def _subject_variants(word: str) -> set[str]:
        word = word.lower().strip()

        variants = {word}

        if word.endswith("f"):
            variants.add(word[:-1] + "ves")

        elif word.endswith("fe"):
            variants.add(word[:-2] + "ves")

        elif word.endswith(
            ("s", "x", "z", "ch", "sh")
        ):
            variants.add(word + "es")

        else:
            variants.add(word + "s")

        return variants

    @staticmethod
    def evaluate(
        *,
        similarity_score: float,
        image_subject: str,
        image_category: str,
        image_confidence: float,
        post_title: str,
        post_content: str,
    ) -> GuardResult:
        if (
            image_confidence
            < settings.vision_confidence_threshold
        ):
            return GuardResult(
                accepted=False,
                reason=(
                    "Image classification confidence is "
                    "below the required threshold."
                ),
            )

        if (
            similarity_score
            < settings.similarity_threshold
        ):
            return GuardResult(
                accepted=False,
                reason=(
                    "Semantic similarity is below "
                    "the required threshold."
                ),
            )

        post_text = (
            f"{post_title} {post_content}"
        ).lower()

        subject_words = [
            word
            for word in image_subject.lower().split()
            if len(word) > 2
        ]

        subject_matches = False

        for word in subject_words:
            variants = (
                MismatchGuard._subject_variants(
                    word
                )
            )

            if any(
                variant in post_text
                for variant in variants
            ):
                subject_matches = True
                break

        if not subject_matches:
            return GuardResult(
                accepted=False,
                reason=(
                    f"Subject mismatch: detected "
                    f"'{image_subject}' is not supported "
                    f"by the post content."
                ),
            )

        return GuardResult(
            accepted=True,
            reason=(
                "Candidate passed mismatch guard."
            ),
        )