from __future__ import annotations

from pathlib import Path

from deepcoderesearch.schemas.evals import EvalReport, EvalResult
from deepcoderesearch.verification.test_runner import TestRunner


def mini_benchmark(repo_path: Path) -> EvalReport:
    """Runnable micro-benchmark: pytest + import smoke."""

    tr = TestRunner()
    results: list[EvalResult] = []
    py = tr.run_pytest(repo_path)
    results.append(EvalResult(case_name="pytest", passed=py.ok, notes=py.output[:4000]))
    smoke = tr.run_import_smoke(repo_path)
    results.append(EvalResult(case_name="import_smoke", passed=smoke.ok, notes=smoke.output[:2000]))
    agg = sum(1 for r in results if r.passed) / max(1, len(results))
    return EvalReport(results=results, aggregate_score=agg)
