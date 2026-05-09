from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from deepcoderesearch.schemas.trace import TraceEntry


class SqliteStateStore:
    """Persist run summaries and serialized trace rows."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.path))
        conn.execute(
            """CREATE TABLE IF NOT EXISTS traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                step_name TEXT NOT NULL,
                payload TEXT NOT NULL,
                ts TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS runs (
                run_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                payload TEXT NOT NULL,
                ts TEXT NOT NULL
            )"""
        )
        conn.commit()
        return conn

    def save_trace_entry(self, entry: TraceEntry) -> None:
        with self._conn() as c:
            c.execute(
                "INSERT INTO traces (run_id, step_name, payload, ts) VALUES (?,?,?,?)",
                (
                    entry.run_id,
                    entry.step_name,
                    entry.model_dump_json(),
                    datetime.now(tz=UTC).isoformat(),
                ),
            )

    def list_traces(self, run_id: str) -> list[TraceEntry]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT payload FROM traces WHERE run_id=? ORDER BY id ASC", (run_id,)
            ).fetchall()
        return [TraceEntry.model_validate_json(r[0]) for r in rows]

    def upsert_run(self, run_id: str, status: str, summary: dict) -> None:
        with self._conn() as c:
            c.execute(
                """INSERT INTO runs (run_id, status, payload, ts)
                   VALUES (?,?,?,?)
                   ON CONFLICT(run_id) DO UPDATE SET status=excluded.status,
                   payload=excluded.payload, ts=excluded.ts""",
                (run_id, status, json.dumps(summary), datetime.now(tz=UTC).isoformat()),
            )

    def get_run(self, run_id: str) -> dict | None:
        with self._conn() as c:
            row = c.execute("SELECT payload FROM runs WHERE run_id=?", (run_id,)).fetchone()
        if not row:
            return None
        return json.loads(row[0])
