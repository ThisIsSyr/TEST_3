from __future__ import annotations

import networkx as nx

from deepcoderesearch.agents.planner import PlannerAgent
from deepcoderesearch.llm.fake import FakeLLM


def test_planner_outputs_dag_without_cycles() -> None:
    planner = PlannerAgent(FakeLLM())
    plan = planner.run("Generate demo", [])
    ids = [n.task_id for n in plan.nodes]
    g = nx.DiGraph()
    for n in plan.nodes:
        g.add_node(n.task_id)
    for n in plan.nodes:
        for d in n.dependencies:
            g.add_edge(d, n.task_id)
        assert set(n.dependencies).issubset(ids)
    assert nx.is_directed_acyclic_graph(g)

