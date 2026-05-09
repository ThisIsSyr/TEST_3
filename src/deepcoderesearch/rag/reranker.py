from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from deepcoderesearch.rag.retriever import RetrievedChunk


class PassthroughReranker:
    def rerank(self, query: str, chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
        return chunks
