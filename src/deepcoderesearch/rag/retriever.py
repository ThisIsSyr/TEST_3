from __future__ import annotations

from dataclasses import dataclass

from deepcoderesearch.rag.index import InMemoryIndex
from deepcoderesearch.rag.reranker import PassthroughReranker
from deepcoderesearch.schemas.documents import DocumentChunk


@dataclass
class RetrievedChunk:
    chunk: DocumentChunk
    score: float


class HybridRetriever:
    """Keyword + fake embedding fusion, filter by source, top_k, budget-ready."""

    def __init__(
        self,
        index: InMemoryIndex,
        *,
        kw_weight: float = 0.6,
        emb_weight: float = 0.4,
        reranker: PassthroughReranker | None = None,
    ) -> None:
        self.index = index
        self.kw_weight = kw_weight
        self.emb_weight = emb_weight
        self.reranker = reranker or PassthroughReranker()

    def retrieve(
        self,
        query: str,
        *,
        top_k: int = 8,
        source_contains: str | None = None,
    ) -> list[RetrievedChunk]:
        ranked: list[RetrievedChunk] = []
        for ch in self.index.chunks:
            if source_contains and source_contains not in ch.source:
                continue
            kw = self.index.keyword_score(query, ch)
            emb = self.index.semantic_score_fake(query, ch)
            score = self.kw_weight * kw + self.emb_weight * emb
            ranked.append(RetrievedChunk(chunk=ch, score=score))
        ranked.sort(key=lambda x: x.score, reverse=True)
        top = ranked[:top_k]
        return self.reranker.rerank(query, top)
