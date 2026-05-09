from __future__ import annotations

import json
from typing import Any

from deepcoderesearch.schemas.tools import PermissionLevel, ToolResult, ToolSpec
from deepcoderesearch.tools.base import BaseTool


class OpenAPIGeneratorTool(BaseTool):
    """Parse minimal OpenAPI JSON to tool-like definitions (no HTTP execution)."""

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="openapi_parse",
            description="Load OpenAPI spec JSON and list operations as pseudo-tools.",
            input_schema={
                "type": "object",
                "properties": {"spec_json": {"type": "string"}},
                "required": ["spec_json"],
            },
            permission_level=PermissionLevel.read,
            timeout_seconds=30,
        )

    def run(self, inp: dict[str, Any]) -> ToolResult:
        raw = inp.get("spec_json", "{}")
        try:
            spec = json.loads(raw)
        except json.JSONDecodeError as e:
            return ToolResult(ok=False, error=str(e))
        paths = spec.get("paths") or {}
        tools: list[dict[str, Any]] = []
        for p, methods in paths.items():
            if not isinstance(methods, dict):
                continue
            for m, body in methods.items():
                if m.startswith("x-"):
                    continue
                if not isinstance(body, dict):
                    continue
                tools.append(
                    {
                        "path": p,
                        "method": m.upper(),
                        "summary": body.get("summary", ""),
                        "operationId": body.get("operationId", ""),
                    }
                )
        return ToolResult(ok=True, output=json.dumps(tools, ensure_ascii=False), data={"tools": tools})
