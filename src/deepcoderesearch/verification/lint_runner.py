from __future__ import annotations

from pathlib import Path

from deepcoderesearch.verification.test_runner import TestRunner


def run_ruff(test_runner: TestRunner, repo_path: Path):
    return test_runner.run_ruff(repo_path)
