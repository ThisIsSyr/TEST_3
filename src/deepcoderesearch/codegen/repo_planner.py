from __future__ import annotations

from pathlib import Path

from deepcoderesearch.schemas.repo import FileChange, RepoPlan, RepoTreeNode


class RepoPlanner:
    """Lightweight helper to materialize tree summary from disk for diffing."""

    @staticmethod
    def from_path(root: Path, max_depth: int = 4) -> RepoTreeNode:
        def walk(p: Path, depth: int) -> RepoTreeNode:
            if depth >= max_depth or not p.is_dir():
                return RepoTreeNode(name=p.name)
            children: list[RepoTreeNode] = []
            for ch in sorted(p.iterdir(), key=lambda x: x.name):
                if ch.name.startswith("."):
                    continue
                if ch.is_dir():
                    children.append(walk(ch, depth + 1))
                else:
                    children.append(RepoTreeNode(name=ch.name))
            return RepoTreeNode(name=p.name, children=children)

        return walk(root.resolve(), 0)

    @staticmethod
    def merge(plan: RepoPlan, extra: list[FileChange]) -> RepoPlan:
        return RepoPlan(
            repo_tree=plan.repo_tree,
            files_to_create=[*plan.files_to_create, *extra],
            tests=plan.tests,
        )
