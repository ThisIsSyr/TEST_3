from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from deepcoderesearch.schemas.tools import PermissionLevel, ToolResult, ToolSpec
from deepcoderesearch.tools.base import BaseTool


class FileSystemTool(BaseTool):
    """Sandboxed filesystem ops relative to cwd."""

    def __init__(self, root: Path) -> None:
        super().__init__()
        self.root = root.resolve()

    def _safe(self, p: Path) -> Path:
        resolved = (self.root / p).resolve()
        if self.root not in resolved.parents and resolved != self.root:
            raise ValueError("path escapes root")
        return resolved

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="filesystem",
            description="Read/write/list/apply_patch under sandbox root.",
            input_schema={
                "type": "object",
                "properties": {
                    "action": {"type": "string"},
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                    "patch": {"type": "string"},
                },
                "required": ["action"],
            },
            permission_level=PermissionLevel.write,
            timeout_seconds=30.0,
        )

    def run(self, inp: dict[str, Any]) -> ToolResult:
        action = inp.get("action", "")
        rel = inp.get("path", ".")
        try:
            path = self._safe(Path(rel))
        except ValueError as e:
            return ToolResult(ok=False, error=str(e))

        if action == "read_file":
            if not path.is_file():
                return ToolResult(ok=False, error="not a file")
            return ToolResult(ok=True, output=path.read_text(encoding="utf-8", errors="replace"))
        if action == "write_file":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(str(inp.get("content", "")), encoding="utf-8")
            return ToolResult(ok=True, output=f"wrote {path}")
        if action == "list_dir":
            if not path.is_dir():
                return ToolResult(ok=False, error="not a dir")
            names = sorted(p.name for p in path.iterdir())
            return ToolResult(ok=True, output="\n".join(names), data={"entries": names})
        if action == "apply_patch":
            patch_text = str(inp.get("patch", ""))
            return self._apply_patch(path, patch_text)
        return ToolResult(ok=False, error=f"unknown action {action}")

    def _apply_patch(self, target: Path, patch: str) -> ToolResult:
        """Ultra-simplified unified diff: @@ anchor + lines prefixed with + / -."""
        if not target.is_file():
            return ToolResult(ok=False, error="patch target missing")
        text = target.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"@@\s*(.*)", patch)
        if not m:
            return ToolResult(ok=False, error="bad patch format")
        lines = text.splitlines()
        idx = None
        anchor = m.group(1).strip()
        for i, ln in enumerate(lines):
            if anchor and anchor in ln:
                idx = i
                break
        if idx is None:
            idx = max(0, len(lines) - 1)
        new_lines = list(lines[:idx])
        for pl in patch.splitlines():
            if pl.startswith("+") and not pl.startswith("+++"):
                new_lines.append(pl[1:])
            elif pl.startswith("-"):
                continue
            elif pl.startswith("@@"):
                continue
            elif pl.strip():
                new_lines.append(pl)
        rest = lines[idx + 1 :]
        new_lines.extend(rest)
        target.write_text("\n".join(new_lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")
        return ToolResult(ok=True, output=f"patched {target}")
