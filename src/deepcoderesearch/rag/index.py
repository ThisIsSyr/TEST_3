from __future__ import annotations

from deepcoderesearch.ingestion.chunker import TextChunker
from deepcoderesearch.memory.vector_memory import InMemoryEmbeddingScorer
from deepcoderesearch.schemas.documents import DocumentChunk


class InMemoryIndex:
    """Lightweight BM25-ish keyword store + embedding scorer hook."""

    def __init__(
        self,
        chunker: TextChunker | None = None,
        embedding: InMemoryEmbeddingScorer | None = None,
    ) -> None:
        self.chunker = chunker or TextChunker()
        self.embedding = embedding or InMemoryEmbeddingScorer()
        self.chunks: list[DocumentChunk] = []

    def add_documents(self, docs: list[DocumentChunk]) -> None:
        for d in docs:
            for c in self.chunker.chunk(d):
                self.embedding.index_chunk(c.id, c.content)
                self.chunks.append(c)

    def keyword_score(self, query: str, chunk: DocumentChunk) -> float:
        q_terms = set(t.lower() for t in query.split() if len(t) > 1)
        if not q_terms:
            return 0.0
        text = (chunk.content + " " + chunk.summary).lower()
        hits = sum(1 for t in q_terms if t in text)
        return hits / max(1, len(q_terms))

    def semantic_score_fake(self, query: str, chunk: DocumentChunk) -> float:
        return self.embedding.score(query, chunk.id)
