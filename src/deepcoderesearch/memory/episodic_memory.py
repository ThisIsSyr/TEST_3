from __future__ import annotations


class Episode:
    __slots__ = ("run_id", "step", "summary")

    def __init__(self, run_id: str, step: str, summary: str) -> None:
        self.run_id = run_id
        self.step = step
        self.summary = summary


class EpisodicMemory:
    """Append-only episodic notes across runs."""

    def __init__(self) -> None:
        self._items: list[Episode] = []

    def append(self, ep: Episode) -> None:
        self._items.append(ep)

    def for_run(self, run_id: str) -> list[Episode]:
        return [e for e in self._items if e.run_id == run_id]
