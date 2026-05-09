from __future__ import annotations

from collections import deque


class WorkingMemory:
    """Short rolling buffer for active context snippets."""

    def __init__(self, max_items: int = 32) -> None:
        self.max_items = max_items
        self._q: deque[str] = deque(maxlen=max_items)

    def push(self, note: str) -> None:
        self._q.append(note)

    def snapshot(self) -> list[str]:
        return list(self._q)
