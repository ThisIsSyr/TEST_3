from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from deepcoderesearch.ingestion.loader import DocumentLoader
from deepcoderesearch.schemas.documents import DocumentChunk, Modality


class DocxLoader(DocumentLoader):
    def load(self, path: Path) -> list[DocumentChunk]:
        try:
            import docx  # type: ignore[import-untyped]
        except ImportError:
            return [
                DocumentChunk(
                    id=str(uuid4()),
                    source=str(path.resolve()),
                    modality=Modality.docx,
                    content="",
                    summary=f"python-docx not installed; skipped: {path.name}",
                    metadata={"fallback": True, "hint": "pip install python-docx"},
                )
            ]

        doc = docx.Document(str(path))
        paras = [p.text for p in doc.paragraphs if p.text.strip()]
        text = "\n".join(paras)
        return [
            DocumentChunk(
                id=str(uuid4()),
                source=str(path.resolve()),
                modality=Modality.docx,
                content=text,
                summary=text[:280] + ("…" if len(text) > 280 else ""),
                metadata={"paragraphs": len(paras)},
            )
        ]
