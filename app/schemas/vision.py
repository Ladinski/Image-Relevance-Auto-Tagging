from pydantic import BaseModel, ConfigDict, Field, field_validator


class VisionMetadata(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )

    subject: str = Field(
        min_length=1,
        max_length=255,
    )

    category: str = Field(
        min_length=1,
        max_length=100,
    )

    attributes: list[str]

    caption: str = Field(
        min_length=1,
        max_length=1000,
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )

    @field_validator(
        "subject",
        "category",
        "caption",
    )
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError(
                "Value must not be empty"
            )

        return value

    @field_validator("attributes")
    @classmethod
    def clean_attributes(
        cls,
        values: list[str],
    ) -> list[str]:
        return [
            value.strip()
            for value in values
            if value.strip()
        ]