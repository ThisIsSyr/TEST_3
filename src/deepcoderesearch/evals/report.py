from __future__ import annotations

from pathlib import Path

from deepcoderesearch.schemas.evals import EvalReport


def write_markdown_report(report: EvalReport, path: Path) -> None:
    lines = [f"# Eval Report\n\nAggregate: {report.aggregate_score:.3f}\n"]
    for r in report.results:
        lines.append(f"## {r.case_name}: {'PASS' if r.passed else 'FAIL'}\n\n{r.notes}\n")
    path.write_text("\n".join(lines), encoding="utf-8")
