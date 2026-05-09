from __future__ import annotations

import hashlib

from deepcoderesearch.schemas.documents import DocumentChunk


class TextChunker:
    """Split long document chunks into smaller pieces with stable-ish ids."""

    def __init__(self, max_chars: int = 2000, overlap: int = 200) -> None:
        self.max_chars = max_chars
        self.overlap = overlap

    def chunk(self, doc: DocumentChunk) -> list[DocumentChunk]:
        text = doc.content
        if len(text) <= self.max_chars:
            return [doc]

        out: list[DocumentChunk] = []
        start = 0
        part = 0
        while start < len(text):
            end = min(len(text), start + self.max_chars)
            piece = text[start:end]
            h = hashlib.sha256(piece.encode("utf-8", errors="replace")).hexdigest()[:12]
            out.append(
                DocumentChunk(
                    id=f"{doc.id}-p{part}-{h}",
                    source=doc.source,
                    location=doc.location,
                    modality=doc.modality,
                    content=piece,
                    summary=piece[:200],
                    metadata={**doc.metadata, "part": part},
                )
            )
            part += 1
            if end >= len(text):
                break
            start = end - self.overlap
        return out
