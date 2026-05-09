from __future__ import annotations

from pathlib import Path

from deepcoderesearch.schemas.repo import RepoPlan


def write_repo_plan(root: Path, plan: RepoPlan) -> list[Path]:
    written: list[Path] = []
    for fc in [*plan.files_to_create, *plan.tests]:
        dest = (root / fc.path).resolve()
        # avoid path escape
        if root.resolve() not in dest.parents and dest != root.resolve():
            raise ValueError(f"invalid path {fc.path}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(fc.content, encoding="utf-8")
        written.append(dest)
    return written
