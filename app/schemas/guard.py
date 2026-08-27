from pydantic import BaseModel


class GuardResult(BaseModel):
    accepted: bool
    reason: str