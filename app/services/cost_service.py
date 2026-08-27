from app.core.config import settings


class CostService:
    @staticmethod
    def estimate_vision_cost(
        input_tokens: int | None,
        output_tokens: int | None,
    ) -> float:
        input_tokens = input_tokens or 0
        output_tokens = output_tokens or 0

        input_cost = (
            input_tokens
            / 1_000_000
            * settings.openai_vision_input_cost_per_1m
        )

        output_cost = (
            output_tokens
            / 1_000_000
            * settings.openai_vision_output_cost_per_1m
        )

        return input_cost + output_cost

    @staticmethod
    def estimate_embedding_cost(
        input_tokens: int | None,
    ) -> float:
        input_tokens = input_tokens or 0

        return (
            input_tokens
            / 1_000_000
            * settings.openai_embedding_input_cost_per_1m
        )