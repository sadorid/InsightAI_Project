from pydantic import BaseModel
from typing import Any

class AskRequest(BaseModel):
    question: str
    dataset_id: str | None = None

class AskResponse(BaseModel):
    answer: str
    evidence: dict[str, Any] = {}
