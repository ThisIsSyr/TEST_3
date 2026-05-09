from __future__ import annotations

from pathlib import Path

import json

from deepcoderesearch.llm.fake import FakeLLM
from deepcoderesearch.runtime.orchestrator import Orchestrator


def test_fake_llm_workflow_writes_report(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    docs = root / "examples" / "mini_docqa" / "input_docs"
    out = tmp_path / "demo"
    db = tmp_path / "st.sqlite"

    orch = Orchestrator(llm=FakeLLM(), state_db=db, max_repair_iterations=3)
    res = orch.run_workflow(goal="Generate a mini doc QA service", docs_dir=docs, output_dir=out)

    report_path = out / "report.json"
    assert report_path.is_file()
    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert data["run_id"] == res["run_id"]
    assert data["verification"]["passed"] is True
