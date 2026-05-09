from __future__ import annotations

from pathlib import Path

from deepcoderesearch.llm.fake import FakeLLM
from deepcoderesearch.memory.state_store import SqliteStateStore
from deepcoderesearch.runtime.orchestrator import Orchestrator


def test_each_workflow_step_writes_trace(tmp_path: Path) -> None:
    db = tmp_path / "st.sqlite"
    docs = Path(__file__).resolve().parents[1] / "examples" / "mini_docqa" / "input_docs"
    out = tmp_path / "run_out"

    orch = Orchestrator(llm=FakeLLM(), state_db=db, max_repair_iterations=1)
    orch.run_workflow(goal="Smoke", docs_dir=docs, output_dir=out, run_id="trace-run")

    store = SqliteStateStore(db)
    rows = store.list_traces("trace-run")
    step_names = {r.step_name for r in rows}
    for required in {
        "ingest",
        "build_index",
        "planner",
        "researcher",
        "architect",
        "coder",
        "verifier",
        "report",
    }:
        assert required in step_names
