from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from deepcoderesearch.ingestion.loader import DocumentLoader
from deepcoderesearch.schemas.documents import DocumentChunk, Modality


class ImageLoader(DocumentLoader):
    """Placeholder loader: metadata only; optional VLM hook."""

    IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}

    def load(self, path: Path) -> list[DocumentChunk]:
        stat = path.stat()
        meta: dict[str, str | int | float | bool | None] = {
            "size_bytes": stat.st_size,
            "suffix": path.suffix.lower(),
        }
        width = height = None
        try:
            from PIL import Image  # type: ignore[import-untyped]

            with Image.open(path) as im:
                width, height = im.size
                meta["format"] = im.format or ""
        except ImportError:
            meta["pil"] = False
        else:
            meta["width"] = width
            meta["height"] = height

        return [
            DocumentChunk(
                id=str(uuid4()),
                source=str(path.resolve()),
                modality=Modality.image,
                content="",
                summary=f"image placeholder: {path.name} ({meta.get('width','?')}x{meta.get('height','?')})",
                metadata=meta,
            )
        ]

    def summarize_with_vlm(self, path: Path, vlm_generate: str) -> str:
        """Reserved for future VLM integration; returns provided stub string."""
        return vlm_generate
