from __future__ import annotations

from pathlib import Path

from deepcoderesearch.agents.coder import CoderAgent
from deepcoderesearch.schemas.verification import VerificationReport
from deepcoderesearch.codegen.file_writer import write_repo_plan
from deepcoderesearch.schemas.repo import RepoPlan
from deepcoderesearch.schemas.tasks import ArchitectureSpec
from deepcoderesearch.verification.error_classifier import ErrorClassifier
from deepcoderesearch.verification.test_runner import TestRunner


class RepairLoop:
    def __init__(
        self,
        coder: CoderAgent,
        runner: TestRunner,
        max_iterations: int = 3,
    ) -> None:
        self.coder = coder
        self.runner = runner
        self.max_iterations = max_iterations
        self.classifier = ErrorClassifier()

    def run(
        self,
        repo_root: Path,
        initial_plan: RepoPlan,
        arch: ArchitectureSpec,
        verify_fn,
    ) -> tuple[VerificationReport, RepoPlan, int]:
        """verify_fn: (repo_path: Path) -> VerificationReport."""

        plan = initial_plan
        iterations = 0
        write_repo_plan(repo_root, plan)
        report = verify_fn(repo_root)
        while not report.passed and iterations < self.max_iterations:
            iterations += 1
            fail_blob = "\n".join(report.failures)
            cat = self.classifier.classify(fail_blob)
            hint = f"repair iteration {iterations}; category={cat.value}; log:\n{fail_blob[:4000]}"
            plan = self.coder.run(arch, repair_hint=hint)
            write_repo_plan(repo_root, plan)
            report = verify_fn(repo_root)
        return report, plan, iterations
