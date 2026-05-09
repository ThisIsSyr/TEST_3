from __future__ import annotations

import pytest

from deepcoderesearch.runtime.exceptions import HumanRejectedError
from deepcoderesearch.runtime.human_gate import FakeHumanGate, HumanDecision, HumanGate
from deepcoderesearch.runtime.policies import PolicyConfig
from deepcoderesearch.schemas.tools import PermissionLevel


def test_human_gate_requires_approval_for_shell() -> None:
    gate = HumanGate(PolicyConfig(), ask_fn=lambda name, _: HumanDecision("reject"))

    with pytest.raises(HumanRejectedError):
        gate.check_tool("shell", PermissionLevel.execute, {"argv": "pytest -q"})


def test_human_gate_skips_reads() -> None:
    calls: list[int] = []

    def boom(_tool: str, _p: dict) -> HumanDecision:
        calls.append(1)
        return HumanDecision("reject")

    gate = HumanGate(PolicyConfig(), ask_fn=boom)
    gate.check_tool("filesystem", PermissionLevel.read, {"action": "read_file"})
    assert calls == []
