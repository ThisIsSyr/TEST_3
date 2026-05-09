from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from deepcoderesearch.llm.base import BaseLLM


class BaseAgent(ABC):
    def __init__(self, llm: BaseLLM, name: str) -> None:
        self.llm = llm
        self.name = name

    @abstractmethod
    def run(self, **kwargs: Any) -> Any:
        raise NotImplementedError
