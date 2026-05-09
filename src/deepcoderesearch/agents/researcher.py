from __future__ import annotations

import json
from typing import Any

from deepcoderesearch.agents.base import BaseAgent
from deepcoderesearch.llm.base import BaseLLM
from deepcoderesearch.rag.context_builder import ContextBuilder, TieredContext
from deepcoderesearch.rag.retriever import HybridRetriever
from deepcoderesearch.schemas.tasks import ResearchBrief, TaskPlan


class ResearcherAgent(BaseAgent):
    def __init__(self, llm: BaseLLM, retriever: HybridRetriever) -> None:
        super().__init__(llm, "researcher")
        self.retriever = retriever
        self.context_builder = ContextBuilder(retriever)

    def run(self, plan: TaskPlan, extra_query: str = "", **_: Any) -> ResearchBrief:
        q = " ".join(n.description for n in plan.nodes) + " " + extra_query
        hits = self.context_builder.retrieve_relevant(q, top_k=6)
        tier = TieredContext(
            p0_user_goal="research synthesis",
            p0_acceptance="",
            p1_chunks=hits,
            p5_external_notes="",
        )
        ctx = self.context_builder.build(tier)
        prompt = (
            "You are ResearcherAgent. Return JSON ResearchBrief with key_findings,"
            "cited_chunks,external_notes,risks,open_questions.\n"
            f"context:\n{ctx}\n"
        )
        raw = self.llm.generate(prompt)
        data = raw if isinstance(raw, dict) else json.loads(raw)
        return ResearchBrief.model_validate(data)
