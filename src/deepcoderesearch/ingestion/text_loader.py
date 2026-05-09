from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from deepcoderesearch.ingestion.loader import DocumentLoader
from deepcoderesearch.schemas.documents import DocumentChunk, Modality


class TextLoader(DocumentLoader):
    """Full implementation for `.txt`, `.md`, `.text`, and generic text-compatible files."""

    EXT = {".txt", ".md", ".markdown", ".text", ".rst"}

    def can_handle_static(self, path: Path) -> bool:
        return path.suffix.lower() in self.EXT or path.suffix.lower() == ""

    def load(self, path: Path) -> list[DocumentChunk]:
        text = path.read_text(encoding="utf-8", errors="replace")
        cid = str(uuid4())
        return [
            DocumentChunk(
                id=cid,
                source=str(path.resolve()),
                modality=Modality.text,
                content=text,
                summary=text[:280] + ("…" if len(text) > 280 else ""),
                metadata={"lines": len(text.splitlines())},
            )
        ]
