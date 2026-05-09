from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LLMCallSummary(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    model_hint: str = ""
    prompt_len: int = 0


class ArtifactRef(BaseModel):
    kind: str
    path: str


class TraceEntry(BaseModel):
    run_id: str
    step_name: str
    input_summary: str = ""
    output_summary: str = ""
    tool_calls: list[str] = Field(default_factory=list)
    llm_calls: list[LLMCallSummary] = Field(default_factory=list)
    artifacts: list[ArtifactRef] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    started_at: datetime | None = None
    ended_at: datetime | None = None


class WorkflowStepSummary(BaseModel):
    step_name: str
    ok: bool = True
