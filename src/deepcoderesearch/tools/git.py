from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from deepcoderesearch.schemas.tools import PermissionLevel, ToolResult, ToolSpec
from deepcoderesearch.tools.base import BaseTool


class GitTool(BaseTool):
    def __init__(self, repo: Path):
        super().__init__()
        self.repo = repo.resolve()

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="git",
            description="Thin git wrapper (status / diff).",
            input_schema={
                "type": "object",
                "properties": {"args": {"type": "string"}},
                "required": ["args"],
            },
            permission_level=PermissionLevel.execute,
            timeout_seconds=60,
        )

    def run(self, inp: dict[str, Any]) -> ToolResult:
        args = inp.get("args", "status").split()
        cmd = ["git", "-C", str(self.repo), *args]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=self.spec.timeout_seconds)
        out = proc.stdout + proc.stderr
        return ToolResult(ok=proc.returncode == 0, output=out.strip())
