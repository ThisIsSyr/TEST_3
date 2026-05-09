from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Modality(str, Enum):
    text = "text"
    pdf = "pdf"
    docx = "docx"
    pptx = "pptx"
    image = "image"
    unknown = "unknown"


class ChunkLocation(BaseModel):
    page: int | None = None
    slide: int | None = None
    paragraph: int | None = None
    char_start: int | None = None
    char_end: int | None = None


class DocumentChunk(BaseModel):
    """Unified chunk emitted by document loaders."""

    id: str
    source: str
    location: ChunkLocation | None = None
    modality: Modality = Modality.text
    content: str
    summary: str = ""
    metadata: dict[str, str | int | float | bool | None] = Field(default_factory=dict)
