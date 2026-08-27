from app.core.config import settings
from app.schemas.guard import GuardResult


class MismatchGuard:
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
        if image_confidence < settings.vision_confidence_threshold:
            return GuardResult(
                accepted=False,
                reason=(
                    "Image classification confidence is "
                    "below the required threshold."
                ),
            )

        if similarity_score < settings.similarity_threshold:
            return GuardResult(
                accepted=False,
                reason=(
                    "Semantic similarity is below "
                    "the required threshold."
                ),
            )

        normalized_subject = image_subject.lower().strip()

        post_text = (
            f"{post_title} {post_content}"
        ).lower()

        subject_words = [
            word
            for word in normalized_subject.split()
            if len(word) > 2
        ]

        subject_matches = any(
            word in post_text
            for word in subject_words
        )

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
            reason="Candidate passed mismatch guard.",
        )