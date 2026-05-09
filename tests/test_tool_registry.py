from __future__ import annotations

from pathlib import Path

import pytest

from deepcoderesearch.tools.filesystem import FileSystemTool
from deepcoderesearch.tools.registry import ToolRegistry, UnknownToolError


def test_registry_register_and_unknown(tmp_path: Path) -> None:
    reg = ToolRegistry()
    reg.register(FileSystemTool(tmp_path))

    specs = reg.list_specs()
    assert any(s["name"] == "filesystem" for s in specs)

    with pytest.raises(UnknownToolError):
        reg.get("missing_tool")


def test_registry_schema_requires_action(tmp_path: Path) -> None:
    reg = ToolRegistry()
    reg.register(FileSystemTool(tmp_path))
    with pytest.raises(ValueError):
        reg.validate_input("filesystem", {"path": "."})
