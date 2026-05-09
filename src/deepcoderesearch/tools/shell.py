from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from deepcoderesearch.schemas.tools import PermissionLevel, ToolResult, ToolSpec
from deepcoderesearch.tools.base import BaseTool


class ShellTool(BaseTool):
    def __init__(self, cwd: Path, allowlist: list[str] | None = None, timeout_seconds: float = 120):
        super().__init__()
        self.cwd = cwd.resolve()
        self.allowlist = allowlist or ["pytest", "ruff", "python"]
        self._timeout = timeout_seconds

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="shell",
            description="Run allow-listed shell commands in cwd.",
            input_schema={
                "type": "object",
                "properties": {"argv": {"type": "string"}},
                "required": ["argv"],
            },
            permission_level=PermissionLevel.execute,
            timeout_seconds=self._timeout,
        )

    def run(self, inp: dict[str, Any]) -> ToolResult:
        argv = inp.get("argv", "")
        if not isinstance(argv, str):
            return ToolResult(ok=False, error="argv must be str")
        parts = argv.strip().split()
        if not parts:
            return ToolResult(ok=False, error="empty argv")
        exe = Path(parts[0]).name if parts else ""
        if exe not in self.allowlist:
            return ToolResult(ok=False, error=f"command not allowed: {exe}")

        proc = subprocess.run(parts, cwd=self.cwd, capture_output=True, text=True, timeout=self._timeout)
        out = (proc.stdout or "") + (proc.stderr or "")
        return ToolResult(ok=proc.returncode == 0, output=out, data={"code": proc.returncode})
