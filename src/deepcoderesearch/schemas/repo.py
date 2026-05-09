from __future__ import annotations

from pydantic import BaseModel, Field


class RepoTreeNode(BaseModel):
    name: str
    children: list[RepoTreeNode] = Field(default_factory=list)


class FileChange(BaseModel):
    path: str
    content: str
    action: str = "create"  # create | update


class RepoPlan(BaseModel):
    repo_tree: RepoTreeNode
    files_to_create: list[FileChange] = Field(default_factory=list)
    tests: list[FileChange] = Field(default_factory=list)
