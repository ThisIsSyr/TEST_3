from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from deepcoderesearch.ingestion.loader import DocumentLoader
from deepcoderesearch.schemas.documents import ChunkLocation, DocumentChunk, Modality


class PDFLoader(DocumentLoader):
    def load(self, path: Path) -> list[DocumentChunk]:
        try:
            from pypdf import PdfReader
        except ImportError:
            return [
                DocumentChunk(
                    id=str(uuid4()),
                    source=str(path.resolve()),
                    modality=Modality.pdf,
                    content="",
                    summary=f"pypdf not installed; PDF not extracted: {path.name}",
                    metadata={"fallback": True, "hint": "pip install pypdf"},
                )
            ]

        reader = PdfReader(str(path))
        chunks: list[DocumentChunk] = []
        for i, page in enumerate(reader.pages):
            txt = page.extract_text() or ""
            chunks.append(
                DocumentChunk(
                    id=str(uuid4()),
                    source=str(path.resolve()),
                    location=ChunkLocation(page=i + 1),
                    modality=Modality.pdf,
                    content=txt,
                    summary=(txt[:200] + "…") if len(txt) > 200 else txt,
                    metadata={"page": i + 1},
                )
            )
        return chunks or [
            DocumentChunk(
                id=str(uuid4()),
                source=str(path.resolve()),
                modality=Modality.pdf,
                content="",
                summary="empty pdf",
                metadata={},
            )
        ]
