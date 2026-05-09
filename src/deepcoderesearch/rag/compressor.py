from __future__ import annotations


class SimpleCompressor:
    """Trim very long literals for context packing."""

    def __init__(self, max_piece: int = 1500) -> None:
        self.max_piece = max_piece

    def maybe_compress(self, text: str) -> str:
        if len(text) <= self.max_piece:
            return text
        return text[: self.max_piece] + "\n...[compressed]"
