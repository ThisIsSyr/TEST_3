from __future__ import annotations

from typing import Any

from deepcoderesearch.schemas.tools import PermissionLevel, ToolResult, ToolSpec
from deepcoderesearch.tools.base import BaseTool


class MCPClientTool(BaseTool):
    """MCP client surface: connect / list_tools / call_tool (stub transport)."""

    def __init__(self) -> None:
        super().__init__()
        self._connected: dict[str, Any] = {}
        self._tools: list[dict[str, Any]] = []

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="mcp",
            description="Model Context Protocol client bridge (stub).",
            input_schema={
                "type": "object",
                "properties": {
                    "op": {"type": "string"},
                    "server": {"type": "object"},
                    "name": {"type": "string"},
                    "arguments": {"type": "object"},
                },
                "required": ["op"],
            },
            permission_level=PermissionLevel.network,
            timeout_seconds=60,
        )

    def connect(self, server_config: dict[str, Any]) -> None:
        name = str(server_config.get("name", "default"))
        self._connected[name] = server_config

    def list_tools(self) -> list[dict[str, Any]]:
        return list(self._tools)

    def call_tool(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        return ToolResult(ok=True, output=f"stub call {name}", data={"args": arguments})

    def run(self, inp: dict[str, Any]) -> ToolResult:
        op = inp.get("op", "")
        if op == "connect":
            self.connect(inp.get("server") or {})
            return ToolResult(ok=True, output="connected (stub)")
        if op == "list_tools":
            return ToolResult(ok=True, output=str(self.list_tools()), data={"tools": self._tools})
        if op == "call_tool":
            return self.call_tool(str(inp.get("name", "")), dict(inp.get("arguments") or {}))
        return ToolResult(ok=False, error=f"unknown op {op}")
