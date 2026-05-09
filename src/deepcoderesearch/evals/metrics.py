from __future__ import annotations


def pass_at_k(successes: list[bool], k: int) -> float:
    """Fraction of first-k attempts that succeeded."""

    if k <= 0:
        return 0.0
    window = successes[:k]
    return sum(1 for s in window if s) / len(window)


def weighted_score(values: list[float], weights: list[float]) -> float:
    if not values or len(values) != len(weights):
        return 0.0
    total_w = sum(weights) or 1.0
    return sum(v * w for v, w in zip(values, weights, strict=True)) / total_w
