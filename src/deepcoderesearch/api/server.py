from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI

from deepcoderesearch.api.routes import register_routes
from deepcoderesearch.runtime.human_gate import HumanDecision
from deepcoderesearch.runtime.orchestrator import Orchestrator


def create_app(
    *,
    state_store_path: Path | None = None,
    decision_store: dict[str, HumanDecision] | None = None,
    orchestrator_factory=None,
) -> FastAPI:
    app = FastAPI(title="DeepCodeResearch-MS API", version="0.1.0")
    db = state_store_path or Path.home() / ".deepcoderesearch" / "state.sqlite"
    dec = decision_store if decision_store is not None else {}

    def _factory():
        return orchestrator_factory() if orchestrator_factory else Orchestrator(state_db=db)

    register_routes(app, orchestrator_factory=_factory, state_store_path=db, decision_store=dec)
    return app
