from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from deepcoderesearch.schemas.tools import PermissionLevel, ToolResult, ToolSpec


class BaseTool(ABC):
    def __init__(self) -> None:
        pass

    @property
    @abstractmethod
    def spec(self) -> ToolSpec:
        raise NotImplementedError

    @abstractmethod
    def run(self, inp: dict[str, Any]) -> ToolResult:
        raise NotImplementedError
