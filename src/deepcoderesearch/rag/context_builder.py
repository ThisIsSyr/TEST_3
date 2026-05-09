from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum

from deepcoderesearch.rag.compressor import SimpleCompressor
from deepcoderesearch.rag.retriever import HybridRetriever, RetrievedChunk


class Priority(IntEnum):
    P0 = 0
    P1 = 1
    P2 = 2
    P3 = 3
    P4 = 4
    P5 = 5


@dataclass
class ContextBudget:
    max_chars: int = 12_000


@dataclass
class TieredContext:
    """Ordered sections P0..P5 for prompt assembly."""

    p0_user_goal: str = ""
    p0_acceptance: str = ""
    p1_chunks: list[RetrievedChunk] = field(default_factory=list)
    p2_api_defs: str = ""
    p3_code_symbols: str = ""
    p4_error_summary: str = ""
    p5_external_notes: str = ""


class ContextBuilder:
    """Build context with strict priority and char budget."""

    def __init__(self, retriever: HybridRetriever, compressor: SimpleCompressor | None = None) -> None:
        self.retriever = retriever
        self.compressor = compressor or SimpleCompressor()

    def retrieve_relevant(self, goal: str, top_k: int = 6) -> list[RetrievedChunk]:
        return self.retriever.retrieve(goal, top_k=top_k)

    def build(self, tier: TieredContext, budget: ContextBudget | None = None) -> str:
        budget = budget or ContextBudget()
        parts: list[tuple[int, str]] = []

        def add(level: Priority, title: str, body: str) -> None:
            if body.strip():
                parts.append((level, f"=== {title} ===\n{body.strip()}\n"))

        add(Priority.P0, "User goal / acceptance", f"{tier.p0_user_goal}\n{tier.p0_acceptance}")
        chunk_text = "\n".join(
            self.compressor.maybe_compress(rc.chunk.content) for rc in tier.p1_chunks
        )
        add(Priority.P1, "Document chunks", chunk_text)
        add(Priority.P2, "API / interfaces", tier.p2_api_defs)
        add(Priority.P3, "Code symbols", tier.p3_code_symbols)
        add(Priority.P4, "Recent errors", tier.p4_error_summary)
        add(Priority.P5, "External research", tier.p5_external_notes)

        parts.sort(key=lambda x: x[0])
        out: list[str] = []
        used = 0
        for _, block in parts:
            if used + len(block) > budget.max_chars:
                remain = budget.max_chars - used
                if remain > 50:
                    out.append(block[:remain] + "\n...[truncated]")
                break
            out.append(block)
            used += len(block)
        return "\n".join(out).strip()
