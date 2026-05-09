from __future__ import annotations

from pydantic import BaseModel, Field


class TaskNode(BaseModel):
    task_id: str
    name: str
    description: str
    dependencies: list[str] = Field(default_factory=list)
    required_tools: list[str] = Field(default_factory=list)
    expected_artifact: str = ""
    acceptance_check: str = ""


class TaskPlan(BaseModel):
    nodes: list[TaskNode]


class ResearchBrief(BaseModel):
    key_findings: list[str] = Field(default_factory=list)
    cited_chunks: list[str] = Field(default_factory=list)
    external_notes: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)


class ArchitectureModule(BaseModel):
    name: str
    responsibility: str = ""


class InterfaceSpec(BaseModel):
    name: str
    definition: str = ""


class DataModel(BaseModel):
    name: str
    fields: list[str] = Field(default_factory=list)


class ArchitectureSpec(BaseModel):
    modules: list[ArchitectureModule] = Field(default_factory=list)
    interfaces: list[InterfaceSpec] = Field(default_factory=list)
    data_models: list[DataModel] = Field(default_factory=list)
    tradeoffs: list[str] = Field(default_factory=list)
    test_strategy: list[str] = Field(default_factory=list)
