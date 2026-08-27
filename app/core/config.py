from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Image Relevance & Auto-Tagging"

    database_url: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/image_relevance"
    )

    openai_api_key: str = ""
    openai_vision_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    vision_confidence_threshold: float = 0.70

    openai_vision_input_cost_per_1m: float = 0.0
    openai_vision_output_cost_per_1m: float = 0.0
    openai_embedding_input_cost_per_1m: float = 0.0

    similarity_threshold: float = 0.30
    vision_confidence_threshold: float = 0.70


    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()