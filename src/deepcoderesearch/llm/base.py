from __future__ import annotations

import json
from abc import ABC, abstractmethod
from collections.abc import Iterator
from typing import Any

from pydantic import BaseModel


class BaseLLM(ABC):
    """LLM abstraction: generation, streaming, token counting."""

    @abstractmethod
    def generate(self, prompt: str, schema: type[BaseModel] | None = None) -> str | dict[str, Any]:
        """Return text or parsed dict when schema is provided."""

    def stream_generate(self, prompt: str) -> Iterator[str]:
        text = self.generate(prompt)
        if isinstance(text, dict):
            yield json.dumps(text, ensure_ascii=False)
        else:
            yield text

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Approximate token count for budgeting."""
