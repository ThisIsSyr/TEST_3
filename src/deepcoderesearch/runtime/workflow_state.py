from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Any


class RunPhase(str, Enum):
    ingest = "ingest"
    index_build = "index_build"
    plan = "plan"
    research = "research"
    architect = "architect"
    human_review_arch = "human_review_arch"
    codegen = "codegen"
    verify = "verify"
    repair = "repair"
    report = "report"


@dataclass
class WorkflowSnapshot:
    run_id: str
    phase: RunPhase = RunPhase.ingest
    goal: str = ""
    output_dir: Path | None = None
    doc_paths: list[str] = field(default_factory=list)
    summaries: dict[str, Any] = field(default_factory=dict)
    timestamps: dict[str, str] = field(default_factory=dict)

    def touch(self, phase: RunPhase) -> None:
        self.phase = phase
        self.timestamps[phase.value] = datetime.now(tz=UTC).isoformat()
