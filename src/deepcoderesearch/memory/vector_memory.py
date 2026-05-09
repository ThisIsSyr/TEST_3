from __future__ import annotations

import math
from collections import Counter


def _freq_vec(text: str) -> Counter[int]:
    toks = [t for t in "".join(ch.lower() if ch.isalnum() else " " for ch in text).split() if t]
    return Counter(hash(t) % 1024 for t in toks)


class InMemoryEmbeddingScorer:
    """Fake embeddings via hashed bag-of-char n-grams cosine similarity."""

    def __init__(self) -> None:
        self._vecs: dict[str, Counter[int]] = {}

    def index_chunk(self, chunk_id: str, content: str) -> None:
        self._vecs[chunk_id] = _freq_vec(content)

    def score(self, query: str, chunk_id: str) -> float:
        qv = _freq_vec(query)
        dv = self._vecs.get(chunk_id, Counter())
        if not qv or not dv:
            return 0.0
        dot = sum(qv[k] * dv.get(k, 0) for k in qv)
        nq = math.sqrt(sum(v * v for v in qv.values()))
        nd = math.sqrt(sum(v * v for v in dv.values()))
        if nq == 0 or nd == 0:
            return 0.0
        return dot / (nq * nd)
