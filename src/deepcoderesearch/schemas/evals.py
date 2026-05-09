from __future__ import annotations

from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    name: str
    description: str = ""
    input_path: str | None = None


class EvalResult(BaseModel):
    case_name: str
    passed: bool
    score: float = 0.0
    notes: str = ""


class EvalReport(BaseModel):
    results: list[EvalResult] = Field(default_factory=list)
    aggregate_score: float = 0.0
