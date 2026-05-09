from __future__ import annotations

from typing import Any

from deepcoderesearch.tools.base import BaseTool


class UnknownToolError(KeyError):
    pass


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.spec.name] = tool

    def get(self, name: str) -> BaseTool:
        if name not in self._tools:
            raise UnknownToolError(name)
        return self._tools[name]

    def list_specs(self) -> list[dict[str, Any]]:
        return [t.spec.model_dump() for t in self._tools.values()]

    def validate_input(self, name: str, inp: dict[str, Any]) -> dict[str, Any]:
        tool = self.get(name)
        schema = tool.spec.input_schema
        if not schema:
            return inp
        props = schema.get("properties") or {}
        required = set(schema.get("required") or [])
        missing = [k for k in required if k not in inp]
        if missing:
            raise ValueError(f"missing required fields for {name}: {missing}")
        for k, v in inp.items():
            if k in props and "type" in props[k]:
                expected = props[k]["type"]
                if expected == "string" and not isinstance(v, str):
                    raise ValueError(f"{name}.{k} must be str")
                if expected == "integer" and not isinstance(v, int):
                    raise ValueError(f"{name}.{k} must be int")
                if expected == "object" and not isinstance(v, dict):
                    raise ValueError(f"{name}.{k} must be dict")
        return inp
