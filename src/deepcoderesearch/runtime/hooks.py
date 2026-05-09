from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from typing import Any, DefaultDict


HookFn = Callable[[str, dict[str, Any]], None]


class HookBus:
    """Lightweight lifecycle hooks (pre/post step, tool call) — pluggable extensions."""

    def __init__(self) -> None:
        self._hooks: DefaultDict[str, list[HookFn]] = defaultdict(list)

    def on(self, name: str, fn: HookFn) -> None:
        self._hooks[name].append(fn)

    def emit(self, name: str, payload: dict[str, Any]) -> None:
        for fn in list(self._hooks.get(name, [])):
            fn(name, payload)
