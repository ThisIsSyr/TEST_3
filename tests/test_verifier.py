from __future__ import annotations

from pathlib import Path

from deepcoderesearch.llm.fake import FakeLLM
from deepcoderesearch.agents.verifier import VerifierAgent
from deepcoderesearch.verification.error_classifier import ErrorCategory, ErrorClassifier
from deepcoderesearch.verification.test_runner import TestRunner


def test_error_classifier_buckets() -> None:
    clf = ErrorClassifier()
    assert clf.classify("ModuleNotFoundError: x") == ErrorCategory.ModuleNotFoundError
    assert clf.classify("SyntaxError: bad") == ErrorCategory.SyntaxError
    assert clf.classify("ImportError") == ErrorCategory.ImportError
    assert clf.classify("AssertionError") == ErrorCategory.AssertionError
    assert clf.classify("TimeoutExpired") == ErrorCategory.Timeout
    assert clf.classify("ToolError boom") == ErrorCategory.ToolError
    assert clf.classify("weird blob") == ErrorCategory.Unknown


def test_verifier_runs_checks_on_empty_repo_reports_failure(tmp_path: Path) -> None:
    vf = VerifierAgent(FakeLLM(), TestRunner())
    report = vf.run(tmp_path)
    assert report.passed is False
