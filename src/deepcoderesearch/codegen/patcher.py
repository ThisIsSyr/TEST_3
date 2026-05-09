from __future__ import annotations

from pathlib import Path

from deepcoderesearch.tools.filesystem import FileSystemTool


class UnifiedDiffPatcher:
    def __init__(self, root: Path) -> None:
        self.fs = FileSystemTool(root)

    def apply(self, target_rel: str, patch: str) -> None:
        res = self.fs.run({"action": "apply_patch", "path": target_rel, "patch": patch})
        if not res.ok:
            raise RuntimeError(res.error or res.output)
