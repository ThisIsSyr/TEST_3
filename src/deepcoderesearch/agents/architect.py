from __future__ import annotations

import json
from typing import Any

from deepcoderesearch.agents.base import BaseAgent
from deepcoderesearch.llm.base import BaseLLM
from deepcoderesearch.schemas.tasks import ArchitectureSpec, ResearchBrief


class ArchitectAgent(BaseAgent):
    def __init__(self, llm: BaseLLM) -> None:
        super().__init__(llm, "architect")

    def run(self, brief: ResearchBrief, **_: Any) -> ArchitectureSpec:
        prompt = (
            "You are ArchitectAgent. Return JSON ArchitectureSpec with modules,interfaces,"
            "data_models,tradeoffs,test_strategy.\n"
            f"brief:\n{brief.model_dump_json()}\n"
        )
        raw = self.llm.generate(prompt)
        data = raw if isinstance(raw, dict) else json.loads(raw)
        return ArchitectureSpec.model_validate(data)
