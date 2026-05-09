from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class PermissionLevel(str, Enum):
    read = "read"
    write = "write"
    execute = "execute"
    network = "network"


class ToolSpec(BaseModel):
    name: str
    description: str = ""
    input_schema: dict = Field(default_factory=dict)
    permission_level: PermissionLevel = PermissionLevel.read
    timeout_seconds: float = 60.0


class ToolResult(BaseModel):
    ok: bool
    output: str = ""
    data: dict = Field(default_factory=dict)
    error: str | None = None
