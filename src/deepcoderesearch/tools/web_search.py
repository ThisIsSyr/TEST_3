from __future__ import annotations

import os
from typing import Any

import httpx

from deepcoderesearch.schemas.tools import PermissionLevel, ToolResult, ToolSpec
from deepcoderesearch.tools.base import BaseTool


class WebSearchTool(BaseTool):
    def __init__(self, fake: bool | None = None) -> None:
        super().__init__()
        env_fake = os.environ.get("DEEPCODESEARCH_FAKE_WEB", "").lower()
        self.fake = fake if fake is not None else env_fake in ("1", "true", "yes")

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="web_search",
            description="Web search stub or remote search when wired.",
            input_schema={
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
            permission_level=PermissionLevel.network,
            timeout_seconds=30,
        )

    def run(self, inp: dict[str, Any]) -> ToolResult:
        q = str(inp.get("query", "")).strip()
        if self.fake or not os.environ.get("SERPER_API_KEY"):
            snippets = [
                f"[fake] Overview for: {q}",
                "[fake] Related doc: structured logging best practices",
            ]
            return ToolResult(ok=True, output="\n".join(snippets), data={"results": snippets})
        endpoint = os.environ.get("SERPER_ENDPOINT", "https://google.serper.dev/search")
        key = os.environ["SERPER_API_KEY"]
        with httpx.Client(timeout=30) as client:
            r = client.post(endpoint, headers={"X-API-KEY": key}, json={"q": q})
            r.raise_for_status()
            return ToolResult(ok=True, output=r.text[:8000])
