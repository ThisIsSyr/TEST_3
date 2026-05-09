from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from deepcoderesearch.agents.base import BaseAgent
from deepcoderesearch.llm.base import BaseLLM
from deepcoderesearch.schemas.verification import VerificationReport
from deepcoderesearch.verification.error_classifier import ErrorClassifier
from deepcoderesearch.verification.test_runner import TestRunner


class VerifierAgent(BaseAgent):
    def __init__(self, llm: BaseLLM, runner: TestRunner) -> None:
        super().__init__(llm, "verifier")
        self.runner = runner
        self.classifier = ErrorClassifier()

    def run(self, repo_path: Path, log_excerpt: str = "", **_: Any) -> VerificationReport:
        commands_run: list[str] = []
        failures: list[str] = []
        cats: list[str] = []

        ruff_path = repo_path.resolve()
        ruff = self.runner.run_ruff(repo_path)
        commands_run.append(f"ruff check {repo_path}")

        pytest_res = self.runner.run_pytest(repo_path)
        commands_run.append(f"pytest -q {repo_path}")

        if not pytest_res.ok:
            failures.append(pytest_res.output)
            cats.append(self.classifier.classify(pytest_res.output).value)
        if not ruff.ok:
            failures.append(ruff.output)
            cats.append(self.classifier.classify(ruff.output).value)

        passed = ruff.ok and pytest_res.ok
        suggested_fixes: list[str] = []
        if not passed:
            blob = "\n".join([*failures, log_excerpt])
            prompt = (
                "You are VerifierAgent. failures for JSON VerificationReport with "
                "suggested_fixes only if needed:\nFailures:\n" + blob[:4000] + "\n"
            )
            raw = self.llm.generate(prompt)
            data = raw if isinstance(raw, dict) else json.loads(raw)
            vr = VerificationReport.model_validate(data)
            suggested_fixes = vr.suggested_fixes

        return VerificationReport(
            commands_run=commands_run,
            passed=passed,
            failures=failures,
            error_categories=cats,
            suggested_fixes=suggested_fixes,
        )
