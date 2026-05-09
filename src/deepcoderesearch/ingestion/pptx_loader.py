from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from deepcoderesearch.ingestion.loader import DocumentLoader
from deepcoderesearch.schemas.documents import ChunkLocation, DocumentChunk, Modality


class PptxLoader(DocumentLoader):
    def load(self, path: Path) -> list[DocumentChunk]:
        try:
            from pptx import Presentation  # type: ignore[import-untyped]
        except ImportError:
            return [
                DocumentChunk(
                    id=str(uuid4()),
                    source=str(path.resolve()),
                    modality=Modality.pptx,
                    content="",
                    summary=f"python-pptx not installed; skipped: {path.name}",
                    metadata={"fallback": True, "hint": "pip install python-pptx"},
                )
            ]

        prs = Presentation(str(path))
        chunks: list[DocumentChunk] = []
        for si, slide in enumerate(prs.slides):
            texts: list[str] = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    texts.append(shape.text)
            t = "\n".join(texts)
            chunks.append(
                DocumentChunk(
                    id=str(uuid4()),
                    source=str(path.resolve()),
                    location=ChunkLocation(slide=si + 1),
                    modality=Modality.pptx,
                    content=t,
                    summary=t[:200] + ("…" if len(t) > 200 else ""),
                    metadata={"slide": si + 1},
                )
            )
        return chunks
