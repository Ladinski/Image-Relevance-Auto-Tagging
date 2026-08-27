from sqlalchemy.orm import Session

from app.models.ai_call_log import AICallLog


class AICallLogRepository:
    @staticmethod
    def create(
        db: Session,
        *,
        operation: str,
        model: str,
        input_reference: str,
        input_tokens: int | None,
        output_tokens: int | None,
        estimated_cost: float,
        status: str,
        error_message: str | None = None,
    ) -> AICallLog:
        record = AICallLog(
            operation=operation,
            model=model,
            input_reference=input_reference,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost=estimated_cost,
            status=status,
            error_message=error_message,
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return record