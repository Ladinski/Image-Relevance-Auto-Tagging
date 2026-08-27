import pytest

from app.services.similarity_service import SimilarityService


def test_identical_vectors_have_similarity_one():
    vector = [1.0, 2.0, 3.0]

    score = SimilarityService.cosine_similarity(
        vector,
        vector,
    )

    assert score == pytest.approx(1.0)


def test_orthogonal_vectors_have_similarity_zero():
    vector_a = [1.0, 0.0]
    vector_b = [0.0, 1.0]

    score = SimilarityService.cosine_similarity(
        vector_a,
        vector_b,
    )

    assert score == pytest.approx(0.0)


def test_mismatched_dimensions_raise_error():
    with pytest.raises(
        ValueError,
        match="Embedding dimensions do not match",
    ):
        SimilarityService.cosine_similarity(
            [1.0, 2.0],
            [1.0],
        )


def test_zero_vector_raises_error():
    with pytest.raises(
        ValueError,
        match="Cannot compare zero-length vectors",
    ):
        SimilarityService.cosine_similarity(
            [0.0, 0.0],
            [1.0, 1.0],
        )