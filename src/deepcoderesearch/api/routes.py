from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, FastAPI
from pydantic import BaseModel, Field

from deepcoderesearch.memory.state_store import SqliteStateStore
from deepcoderesearch.runtime.human_gate import HumanDecision, WebHumanGate
from deepcoderesearch.runtime.policies import PolicyConfig


class RunCreate(BaseModel):
    goal: str
    docs_dir: str | None = None
    output_dir: str


class HumanDecisionPayload(BaseModel):
    key: str
    action: str = Field(description="approve|edit|reject")
    edited_payload: dict[str, Any] | None = None
    reason: str | None = None


class RunResponse(BaseModel):
    run_id: str
    status: str


def register_routes(
    app: FastAPI,
    *,
    orchestrator_factory,
    state_store_path: Path,
    decision_store: dict[str, HumanDecision],
):
    router = APIRouter()
    pending_runs: dict[str, dict] = {}

    @router.post("/runs", response_model=RunResponse)
    def create_run(req: RunCreate) -> RunResponse:
        from uuid import uuid4

        oid = str(uuid4())
        out = Path(req.output_dir)
        orch = orchestrator_factory()

        hq = WebHumanGate(PolicyConfig(), decision_store)

        orch.human_gate = hq
        res = orch.run_workflow(goal=req.goal, docs_dir=Path(req.docs_dir or "."), output_dir=out, run_id=oid)
        pending_runs[oid] = res
        return RunResponse(run_id=oid, status="completed")

    @router.get("/runs/{run_id}")
    def get_run(run_id: str) -> dict[str, Any]:
        store = SqliteStateStore(state_store_path)
        row = store.get_run(run_id)
        if row:
            return row
        return pending_runs.get(run_id, {"error": "not found"})

    @router.get("/runs/{run_id}/trace")
    def get_trace(run_id: str) -> list[dict[str, Any]]:
        store = SqliteStateStore(state_store_path)
        return [t.model_dump(mode="json") for t in store.list_traces(run_id)]

    @router.get("/tools")
    def list_tools() -> list[dict[str, Any]]:
        from deepcoderesearch.runtime.orchestrator import build_default_tool_registry

        reg = build_default_tool_registry(Path.cwd())
        return reg.list_specs()

    @router.post("/human-decisions")
    def post_decision(body: HumanDecisionPayload) -> dict[str, str]:
        decision_store[body.key] = HumanDecision(
            action=body.action,
            edited_payload=body.edited_payload,
            reason=body.reason or "",
        )
        return {"status": "ok"}

    app.include_router(router)
