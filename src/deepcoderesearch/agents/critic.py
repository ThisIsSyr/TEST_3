from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field

from deepcoderesearch.agents.base import BaseAgent
from deepcoderesearch.llm.base import BaseLLM


class CriticReport(BaseModel):
    meets_goal: bool = True
    unsupported_claims: list[str] = Field(default_factory=list)
    insufficient_tests: bool = False
    context_pollution: bool = False
    over_mocking: bool = False


class CriticAgent(BaseAgent):
    def __init__(self, llm: BaseLLM) -> None:
        super().__init__(llm, "critic")

    def run(self, goal: str, artifacts_summary: str, **_: Any) -> CriticReport:
        prompt = (
            "You are CriticAgent. Return JSON with meets_goal, unsupported_claims,"
            "insufficient_tests,context_pollution,over_mocking.\n"
            f"goal:\n{goal}\nartifacts:\n{artifacts_summary}\n"
        )
        raw = self.llm.generate(prompt)
        data = raw if isinstance(raw, dict) else json.loads(raw)
        return CriticReport.model_validate(data)
