from __future__ import annotations

import json
import re
from typing import Any

from pydantic import BaseModel, ValidationError

from deepcoderesearch.llm.base import BaseLLM
from deepcoderesearch.schemas.repo import FileChange, RepoPlan, RepoTreeNode
from deepcoderesearch.schemas.tasks import (
    ArchitectureModule,
    ArchitectureSpec,
    DataModel,
    InterfaceSpec,
    ResearchBrief,
    TaskNode,
    TaskPlan,
)


def _tree(name: str, *children: str) -> RepoTreeNode:
    return RepoTreeNode(
        name=name,
        children=[RepoTreeNode(name=c) for c in children],
    )


class FakeLLM(BaseLLM):
    """Deterministic LLM for tests: keyword-driven structured outputs."""

    def count_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)

    def generate(self, prompt: str, schema: type[BaseModel] | None = None) -> str | dict[str, Any]:
        lower = prompt.lower()
        payload: dict[str, Any] | str

        if "planneragent" in lower or ("task plan" in lower and "dag" in lower):
            nodes = [
                TaskNode(
                    task_id="t1",
                    name="ingest",
                    description="Load documents",
                    dependencies=[],
                    required_tools=["filesystem.read_file"],
                    expected_artifact="chunks",
                    acceptance_check="chunks non-empty",
                ),
                TaskNode(
                    task_id="t2",
                    name="implement",
                    description="Implement service",
                    dependencies=["t1"],
                    required_tools=["filesystem.write_file"],
                    expected_artifact="src/",
                    acceptance_check="tests pass",
                ),
            ]
            payload = TaskPlan(nodes=nodes).model_dump()
        elif "researcheragent" in lower or "research brief" in lower:
            payload = ResearchBrief(
                key_findings=["Need a small FastAPI service"],
                cited_chunks=["chunk-1"],
                external_notes=["fake web note"],
                risks=["scope creep"],
                open_questions=["auth?"],
            ).model_dump()
        elif "coderagent" in lower or "repoplan" in lower or "generate repo" in lower:
            main_py = '''"""Mini doc QA — generated for tests."""
from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/qa")
def qa(q: str = ""):
    return {"q": q, "a": "stub"}
'''
            test_py = '''def test_health():
    from mini_service.main import app
    from fastapi.testclient import TestClient
    c = TestClient(app)
    r = c.get("/health")
    assert r.status_code == 200
    assert r.json().get("ok") is True
'''
            plan = RepoPlan(
                repo_tree=_tree("mini_service", "mini_service/main.py", "tests/test_health.py"),
                files_to_create=[
                    FileChange(path="mini_service/__init__.py", content=""),
                    FileChange(path="mini_service/main.py", content=main_py),
                ],
                tests=[FileChange(path="tests/test_health.py", content=test_py)],
            )
            if "repair" in lower or "patch" in lower or "fix" in lower:
                fixed = main_py.replace("return {\"ok\": True}", 'return {"ok": True, "fixed": True}')
                payload = RepoPlan(
                    repo_tree=plan.repo_tree,
                    files_to_create=[
                        fc if fc.path != "mini_service/main.py" else FileChange(path=fc.path, content=fixed)
                        for fc in plan.files_to_create
                    ],
                    tests=plan.tests,
                ).model_dump()
            else:
                payload = plan.model_dump()
        elif "architectagent" in lower:
            payload = ArchitectureSpec(
                modules=[
                    ArchitectureModule(name="api", responsibility="HTTP"),
                    ArchitectureModule(name="core", responsibility="logic"),
                ],
                interfaces=[InterfaceSpec(name="QueryRequest", definition="q: str")],
                data_models=[DataModel(name="Answer", fields=["text"])],
                tradeoffs=["simple over scalable"],
                test_strategy=["pytest"],
            ).model_dump()
        elif "verifieragent" in lower or "verification" in lower:
            passed = "fail" not in lower and "error" not in lower
            payload = {
                "commands_run": ["pytest -q"],
                "passed": passed,
                "failures": [] if passed else ["assertion failed"],
                "error_categories": [] if passed else ["AssertionError"],
                "suggested_fixes": [] if passed else ["Strengthen setup"],
            }
        elif "criticagent" in lower:
            payload = {
                "meets_goal": True,
                "unsupported_claims": [],
                "insufficient_tests": False,
                "context_pollution": False,
                "over_mocking": False,
            }
        else:
            payload = {"echo": prompt[:500]}

        if schema is not None:
            try:
                if isinstance(payload, dict):
                    return schema.model_validate(payload).model_dump()
                return schema.model_validate_json(str(payload)).model_dump()
            except ValidationError:
                m = re.search(r"\{.*\}", prompt, re.DOTALL)
                if m:
                    return schema.model_validate_json(m.group(0)).model_dump()
                return schema.model_validate(payload).model_dump()

        return payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
