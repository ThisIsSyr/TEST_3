from __future__ import annotations

from deepcoderesearch.ingestion.chunker import TextChunker
from deepcoderesearch.memory.vector_memory import InMemoryEmbeddingScorer
from deepcoderesearch.rag.context_builder import ContextBudget, ContextBuilder, TieredContext
from deepcoderesearch.rag.index import InMemoryIndex
from deepcoderesearch.rag.retriever import HybridRetriever
from deepcoderesearch.schemas.documents import DocumentChunk, Modality


def test_context_budget_truncates() -> None:
    scorer = InMemoryEmbeddingScorer()
    idx = InMemoryIndex(chunker=TextChunker(max_chars=800), embedding=scorer)
    body = ("alpha " * 400).strip()
    idx.add_documents(
        [DocumentChunk(id="c1", source="requirements.md", modality=Modality.text, content=body)]
    )
    retriever = HybridRetriever(idx)
    builder = ContextBuilder(retriever)
    hits = builder.retrieve_relevant("alpha", top_k=2)
    tier = TieredContext(
        p0_user_goal="goal",
        p0_acceptance="accept",
        p1_chunks=hits,
        p5_external_notes=("beta " * 2000),
    )
    out = builder.build(tier, ContextBudget(max_chars=300))
    assert len(out) <= 400
    assert "User goal" in out


def test_priority_order_sections() -> None:
    scorer = InMemoryEmbeddingScorer()
    idx = InMemoryIndex(chunker=TextChunker(max_chars=500), embedding=scorer)
    chunk = DocumentChunk(
        id="x",
        source="api.md",
        modality=Modality.text,
        content="interface Foo",
        summary="interfaces",
    )
    idx.add_documents([chunk])
    retriever = HybridRetriever(idx)
    builder = ContextBuilder(retriever)
    rc = builder.retrieve_relevant("interface", top_k=2)
    tier = TieredContext(
        p0_user_goal="Goal",
        p0_acceptance="must pass",
        p1_chunks=rc,
        p2_api_defs="openapi: /foo",
    )
    out = builder.build(tier, ContextBudget(max_chars=2000))
    pos_goal = out.find("User goal")
    pos_docs = out.find("Document chunks")
    pos_api = out.find("API / interfaces")
    assert pos_goal >= 0
    assert pos_docs >= 0
    assert pos_goal < pos_docs < pos_api
