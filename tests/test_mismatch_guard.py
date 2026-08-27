from app.services.mismatch_guard import MismatchGuard


def test_accepts_relevant_fox_candidate():
    result = MismatchGuard.evaluate(
        similarity_score=0.80,
        image_subject="Fox",
        image_category="Animal",
        image_confidence=0.95,
        post_title="The Behavior of Red Foxes",
        post_content=(
            "This article explains how foxes behave "
            "in forests and other environments."
        ),
    )

    assert result.accepted is True
    assert result.reason == (
        "Candidate passed mismatch guard."
    )


def test_rejects_low_similarity_candidate():
    result = MismatchGuard.evaluate(
        similarity_score=0.10,
        image_subject="Fox",
        image_category="Animal",
        image_confidence=0.95,
        post_title="The Behavior of Red Foxes",
        post_content="An article about fox behavior.",
    )

    assert result.accepted is False
    assert "similarity" in result.reason.lower()


def test_rejects_low_confidence_candidate():
    result = MismatchGuard.evaluate(
        similarity_score=0.90,
        image_subject="Fox",
        image_category="Animal",
        image_confidence=0.20,
        post_title="The Behavior of Red Foxes",
        post_content="An article about fox behavior.",
    )

    assert result.accepted is False
    assert "confidence" in result.reason.lower()


def test_rejects_wolf_for_fox_post_even_with_similarity():
    result = MismatchGuard.evaluate(
        similarity_score=0.80,
        image_subject="Wolf",
        image_category="Animal",
        image_confidence=0.95,
        post_title="The Behavior of Red Foxes",
        post_content=(
            "This article discusses foxes and "
            "their behavior in forests."
        ),
    )

    assert result.accepted is False
    assert "subject mismatch" in result.reason.lower()