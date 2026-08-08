from typing import Any

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    dataset_id: int
    question: str = Field(min_length=1, max_length=500)


class QuestionResponse(BaseModel):
    question: str
    question_type: str
    operation: str
    column: str | None = None
    answer: Any
    pii_safe: bool = True
    message: str | None = None
