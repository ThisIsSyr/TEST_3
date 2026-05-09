from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel

from deepcoderesearch.memory.state_store import SqliteStateStore
from deepcoderesearch.schemas.trace import ArtifactRef, LLMCallSummary, TraceEntry


class TraceCollector:
    """Append workflow traces to SQLite-backed store."""

    def __init__(self, store: SqliteStateStore):
        self.store = store

    def emit(
        self,
        *,
        run_id: str,
        step_name: str,
        input_summary: str,
        output_summary: str,
        tool_calls: list[str] | None = None,
        llm_calls: list[LLMCallSummary] | None = None,
        artifacts: list[ArtifactRef] | None = None,
        errors: list[str] | None = None,
    ) -> TraceEntry:
        entry = TraceEntry(
            run_id=run_id,
            step_name=step_name,
            input_summary=input_summary[:8000],
            output_summary=output_summary[:8000],
            tool_calls=tool_calls or [],
            llm_calls=llm_calls or [],
            artifacts=artifacts or [],
            errors=errors or [],
            started_at=datetime.now(tz=UTC),
            ended_at=datetime.now(tz=UTC),
        )
        self.store.save_trace_entry(entry)
        return entry


def summarize(obj: Any, limit: int = 500) -> str:
    if isinstance(obj, BaseModel):
        text = obj.model_dump_json()
    elif isinstance(obj, dict):
        text = json.dumps(obj, ensure_ascii=False, default=str)
    else:
        text = str(obj)
    return text[:limit]
