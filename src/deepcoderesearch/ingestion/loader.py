from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from deepcoderesearch.schemas.documents import DocumentChunk


class DocumentLoader(ABC):
    """Load a file into ``DocumentChunk`` list."""

    @abstractmethod
    def load(self, path: Path) -> list[DocumentChunk]:
        raise NotImplementedError

    @staticmethod
    def can_handle(path: Path) -> bool:
        return path.exists() and path.is_file()
