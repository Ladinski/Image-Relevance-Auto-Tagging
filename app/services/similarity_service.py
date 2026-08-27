import math


class SimilarityService:
    @staticmethod
    def cosine_similarity(
        vector_a: list[float],
        vector_b: list[float],
    ) -> float:
        if len(vector_a) != len(vector_b):
            raise ValueError(
                "Embedding dimensions do not match"
            )

        dot_product = sum(
            a * b
            for a, b in zip(
                vector_a,
                vector_b,
            )
        )

        magnitude_a = math.sqrt(
            sum(
                value * value
                for value in vector_a
            )
        )

        magnitude_b = math.sqrt(
            sum(
                value * value
                for value in vector_b
            )
        )

        if magnitude_a == 0 or magnitude_b == 0:
            raise ValueError(
                "Cannot compare zero-length vectors"
            )

        return (
            dot_product
            / (magnitude_a * magnitude_b)
        )