from __future__ import annotations

import json
import os
from typing import Any

import httpx
from pydantic import BaseModel

from deepcoderesearch.llm.base import BaseLLM


class OpenAILLMAdapter(BaseLLM):
    """OpenAI-compatible HTTP API (configure via OPENAI_API_KEY / OPENAI_API_BASE)."""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key_env: str = "OPENAI_API_KEY",
        api_base_env: str = "OPENAI_API_BASE",
    ) -> None:
        self.model = model
        self._api_key_env = api_key_env
        self._api_base_env = api_base_env

    def count_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)

    def generate(self, prompt: str, schema: type[BaseModel] | None = None) -> str | dict[str, Any]:
        api_key = os.environ.get(self._api_key_env)
        base = os.environ.get(self._api_base_env, "https://api.openai.com/v1").rstrip("/")
        if not api_key:
            raise RuntimeError(f"Missing {self._api_key_env} for OpenAILLMAdapter")

        body: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
        }
        if schema is not None:
            body["response_format"] = {"type": "json_object"}

        with httpx.Client(timeout=120.0) as client:
            r = client.post(
                f"{base}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json=body,
            )
            r.raise_for_status()
            data = r.json()
        content = data["choices"][0]["message"]["content"]
        if schema is not None:
            return schema.model_validate_json(content).model_dump()
        return content
