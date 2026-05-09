from __future__ import annotations

import json
from typing import Any

from deepcoderesearch.agents.base import BaseAgent
from deepcoderesearch.llm.base import BaseLLM
from deepcoderesearch.schemas.repo import RepoPlan
from deepcoderesearch.schemas.tasks import ArchitectureSpec


class CoderAgent(BaseAgent):
    def __init__(self, llm: BaseLLM) -> None:
        super().__init__(llm, "coder")

    def run(self, arch: ArchitectureSpec, repair_hint: str = "", **_: Any) -> RepoPlan:
        prompt = (
            "You are CoderAgent. Return JSON RepoPlan with repo_tree, files_to_create, tests.\n"
            f"architecture:\n{arch.model_dump_json()}\n"
            f"repair_hint:\n{repair_hint}\n"
        )
        raw = self.llm.generate(prompt)
        data = raw if isinstance(raw, dict) else json.loads(raw)
        return RepoPlan.model_validate(data)
