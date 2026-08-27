import pytest
from pydantic import ValidationError

from app.schemas.vision import VisionMetadata


def test_valid_vision_metadata():
    metadata = VisionMetadata(
        subject="Fox",
        category="Animal",
        attributes=[
            "orange fur",
            "pointed ears",
        ],
        caption="A fox standing in a forest.",
        confidence=0.95,
    )

    assert metadata.subject == "Fox"
    assert metadata.confidence == 0.95


def test_confidence_above_one_is_rejected():
    with pytest.raises(ValidationError):
        VisionMetadata(
            subject="Fox",
            category="Animal",
            attributes=[],
            caption="A fox.",
            confidence=1.5,
        )


def test_negative_confidence_is_rejected():
    with pytest.raises(ValidationError):
        VisionMetadata(
            subject="Fox",
            category="Animal",
            attributes=[],
            caption="A fox.",
            confidence=-0.1,
        )


def test_empty_subject_is_rejected():
    with pytest.raises(ValidationError):
        VisionMetadata(
            subject="",
            category="Animal",
            attributes=[],
            caption="An animal.",
            confidence=0.9,
        )


def test_extra_fields_are_rejected():
    with pytest.raises(ValidationError):
        VisionMetadata(
            subject="Fox",
            category="Animal",
            attributes=[],
            caption="A fox.",
            confidence=0.9,
            made_up_field="should fail",
        )