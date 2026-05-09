from __future__ import annotations

import json
from typing import Any

import networkx as nx

from deepcoderesearch.agents.base import BaseAgent
from deepcoderesearch.llm.base import BaseLLM
from deepcoderesearch.schemas.tasks import TaskPlan


class PlannerAgent(BaseAgent):
    def __init__(self, llm: BaseLLM) -> None:
        super().__init__(llm, "planner")

    def run(self, user_goal: str, document_summaries: list[str], **_: Any) -> TaskPlan:
        prompt = (
            "You are PlannerAgent. Produce a TaskPlan DAG JSON with fields task_id,name,"
            "description,dependencies,required_tools,expected_artifact,acceptance_check.\n"
            f"user_goal:\n{user_goal}\n"
            f"summaries:\n{document_summaries}\n"
        )
        raw = self.llm.generate(prompt)
        if isinstance(raw, dict):
            data = raw
        else:
            data = json.loads(raw)
        plan = TaskPlan.model_validate(data)
        self._validate_dag(plan)
        return plan

    @staticmethod
    def _validate_dag(plan: TaskPlan) -> None:
        g = nx.DiGraph()
        ids = [n.task_id for n in plan.nodes]
        for n in plan.nodes:
            g.add_node(n.task_id)
        for n in plan.nodes:
            for d in n.dependencies:
                if d not in ids:
                    raise ValueError(f"dependency {d} missing")
                g.add_edge(d, n.task_id)
        if not nx.is_directed_acyclic_graph(g):
            raise ValueError("TaskPlan contains a cycle")
