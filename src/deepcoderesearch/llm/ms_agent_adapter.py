from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from deepcoderesearch.llm.base import BaseLLM


class MSAgentLLMAdapter(BaseLLM):
    """Optional bridge to MS-Agent when installed; otherwise raises with guidance."""

    def __init__(self) -> None:
        self._backend: Any = None
        try:
            import importlib

            self._ms = importlib.import_module("ms_agent")  # type: ignore[assignment]
        except ImportError as e:
            self._import_error = e
        else:
            self._import_error = None

    def count_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)

    def generate(self, prompt: str, schema: type[BaseModel] | None = None) -> str | dict[str, Any]:
        if self._import_error is not None:
            raise RuntimeError(
                "MS-Agent is not installed. Install `ms-agent` or use FakeLLM/OpenAILLMAdapter."
            ) from self._import_error
        raise NotImplementedError(
            "Wire MSAgentLLMAdapter to your deployment: "
            "subclass and call your MS-Agent runtime here."
        )
